#include <cstdio>
#include <cstdarg>
#include <ctime>
#include <cstdint>
#include <cstdlib>
#include <cstring>
struct ReplayEvent;
struct ReplayEventLink {
    ReplayEvent *object;
    ReplayEventLink *next,*prev;
    void *owner;
};
struct ReplayEvent {
    unsigned char inputs[0x1518];
    unsigned char *inputEnd;
    unsigned char auxiliary[0x384];
    unsigned char *auxEnd;
    ReplayEventLink link;
};
static_assert(sizeof(ReplayEvent)==0x18b4 && offsetof(ReplayEvent,inputEnd)==0x1518&&offsetof(ReplayEvent,auxEnd)==0x18a0&&offsetof(ReplayEvent,link)==0x18a4);
struct ReplayStage {
    unsigned stage,unknown,inputCount,recordBytes;
    unsigned char remaining[0x2558-16];
};
struct ReplayBodyWrite {
    char player[16];
    __time64_t time;
    unsigned long long score;
    unsigned char beforeSlow[0x100];
    float slowRate;
    int stages,characterBase,characterOffset,rank,stageStatus;
    unsigned char rest[8];
};
static_assert(sizeof(ReplayBodyWrite)==0x140 && offsetof(ReplayBodyWrite,slowRate)==0x120 && offsetof(ReplayBodyWrite,stages)==0x124);
struct ReplayFileWrite {
    unsigned magic;
    unsigned short version;
    unsigned char prefix[6];
    unsigned total;
    unsigned char middle[12];
    unsigned encoded,decoded;
};
static_assert(sizeof(ReplayFileWrite)==0x24);
struct ReplayRecording {
    unsigned char taskAndState[0x18];
    ReplayFileWrite *archive;
    ReplayBodyWrite *body;
    ReplayStage *stages[7];
    ReplayEventLink lists[7];
    ReplayEventLink *active;
    unsigned eventCount;
    unsigned char channelsAndState[0x128];
    int currentStage;
    unsigned flags;
};
static_assert(offsetof(ReplayRecording,archive)==0x18 && offsetof(ReplayRecording,stages)==0x20 && offsetof(ReplayRecording,lists)==0x3c && offsetof(ReplayRecording,active)==0xac && offsetof(ReplayRecording,currentStage)==0x1dc && offsetof(ReplayRecording,flags)==0x1e0);
struct ReplayFrameStats {
    unsigned char prefix[0x28];
    double realTicks,expectedTicks;
};
extern "C" {
extern ReplayRecording *recording_replay;
extern ReplayFrameStats *recording_stats;
extern unsigned long long replay_score;
extern const char replay_file_pattern[], replay_title[], replay_title_format[], replay_version[], replay_version_format[], replay_name_format[], replay_date_format[], replay_character_format[], replay_rank_format[], replay_extra_clear[], replay_all_clear[], replay_extra_stage[], replay_stage_format[], replay_stage_range[], replay_score_format[], replay_slow_format[], replay_comment[];
extern const char *replay_ranks[8],*replay_characters[20];
}
int __cdecl format_text_args(char *dst,unsigned cap,const char *fmt,_locale_t loc,va_list args) {
    return _vsprintf_s_l(dst,cap,fmt,loc,args);
}
__declspec(dllexport) int __cdecl format_text(char *dst,unsigned cap,const char *fmt,...) {
    va_list args;va_start(args,fmt);auto size=format_text_args(dst,cap,fmt,nullptr,args);va_end(args);return size;
}
class ScopedLock {
    Lock &value;
public:
    template<class Kind> inline explicit ScopedLock(Kind &lock):value(lock){lock.lock();}
    inline ~ScopedLock() noexcept {value.unlock();}
    ScopedLock(const ScopedLock&)=delete;
    ScopedLock& operator=(const ScopedLock&)=delete;
};
void *debug_memory_resource::do_allocate(unsigned bytes,unsigned) {
    ScopedLock guard(allocation_guard);
    return ::operator new(bytes);
}
void debug_memory_resource::do_deallocate(void *p,unsigned,unsigned) { acquire(allocation_guard); ::operator delete(p); _Mtx_unlock(&allocation_guard); }
static inline ReplayEvent *newReplayEvent() {
    debug_memory_resource mem;
    auto *event=static_cast<ReplayEvent*>(mem.allocate(sizeof(ReplayEvent),alignof(ReplayEvent)));
    std::memset(event,0,sizeof *event);
    event->inputEnd=event->inputs;
    event->auxEnd=event->auxiliary;
    event->link.object=event;
    return event;
}
struct ReplayUserText {unsigned tag,length,kind;char text[1];};
__declspec(dllexport) int __stdcall save_replay_file(const char *fileName,const char *playerName,int,int) {
    auto *replay=recording_replay;
    int first=0,last=0;
    strcpy_s(replay->body->player,9,playerName);
    for(int i=static_cast<int>(std::strlen(playerName));i<8;++i)replay->body->player[i]=' ';
    if(!(replay->flags&1)) {
        auto *event=replay->active->object;
        auto *words=reinterpret_cast<unsigned short*>(event->inputEnd);
        words[0]=0xffff;words[1]=0xffff;words[2]=0xffff;
        event->inputEnd+=6;
        if(event->inputEnd-event->inputs>=sizeof event->inputs) {
            auto *extra=newReplayEvent();
            auto *tail=&replay->lists[replay->currentStage];
            while(tail->next)tail=tail->next;
            if(tail->next){extra->link.next=tail->next;tail->next->prev=&extra->link;}
            tail->next=&extra->link;extra->link.prev=tail;
            ++replay->eventCount;replay->active=&extra->link;
        }
    }
    char path[256];
    format_text(path,sizeof(path),replay_file_pattern,fileName);
    unsigned size=sizeof(ReplayBodyWrite);
    int stages=0;
    for(int k=0;k<7;++k) {
        auto *stage=replay->stages[k];
        if(!stage)continue;
        last=k;
        if(!first)first=k;
        if(!(replay->flags&1))stage->recordBytes=0;
        size+=sizeof *stage;
        for(auto *link=replay->lists[k].next;link;link=link->next) {
            auto *event=link->object;
            const int inputCount=(event->inputEnd-event->inputs)/6;
            const int total=inputCount*6+static_cast<int>(event->auxEnd-event->auxiliary);
            size+=total;
            if(!(replay->flags&1)) {
                stage->recordBytes+=total;
                stage->inputCount+=(event->inputEnd-event->inputs)/6;
            }
        }
        ++stages;
    }
    replay->body->stages=stages;
    replay->body->score=replay_score;
    replay->body->slowRate=100.0f-100.0f*static_cast<float>(recording_stats->realTicks/recording_stats->expectedTicks);
    unsigned char *decoded;
    {
        std::lock_guard<StorageLock> hold(allocation_guard);
        decoded=static_cast<unsigned char*>(std::malloc(size));
    }
    if(!decoded)return 0;
    std::memcpy(decoded,replay->body,sizeof(ReplayBodyWrite));
    unsigned written=sizeof(ReplayBodyWrite);
    for(int k=0;k<7;++k) {
        auto *stage=replay->stages[k];
        if(!stage)continue;
        std::memmove(decoded+written,stage,sizeof *stage);written+=sizeof *stage;
        for(auto *link=replay->lists[k].next;link;link=link->next) {
            auto *event=link->object;
            const int bytes=(event->inputEnd-event->inputs)/6*6;
            std::memmove(decoded+written,event->inputs,bytes);written+=bytes;
        }
        for(auto *link=replay->lists[k].next;link;link=link->next) {
            auto *event=link->object;
            const int bytes=static_cast<int>(event->auxEnd-event->auxiliary);
            std::memmove(decoded+written,event->auxiliary,bytes);written+=bytes;
        }
    }
    unsigned encodedSize;
    auto *encoded=compress_archive(decoded,written,&encodedSize);
    {
        std::lock_guard<StorageLock> hold(allocation_guard);
        std::free(decoded);
    }
    encrypt_payload(encoded,encodedSize,0x7d,0x3a,0x100,encodedSize);
    encrypt_payload(encoded,encodedSize,0x5c,0xe1,0x400,encodedSize);
    replay->archive->decoded=written;
    replay->archive->encoded=encodedSize;
    replay->archive->total=encodedSize+sizeof(ReplayFileWrite);
    _chdir(captureDirectory);
    capture_open(path);
    capture_write(replay->archive,sizeof(ReplayFileWrite));
    capture_write(encoded,encodedSize);
    if(encoded) {
        std::lock_guard<StorageLock> hold(allocation_guard);
        std::free(encoded);
    }
    ReplayUserText *user;
    {
        std::lock_guard<StorageLock> hold(allocation_guard);
        user=static_cast<ReplayUserText*>(std::malloc(0xffff));
    }
    std::memset(user,0,0xffff);
    user->tag=0x52455355;
    char *text=user->text;
    text+=format_text(text,256,replay_title_format,replay_title);
    text+=format_text(text,256,replay_version_format,replay_version);
    text+=format_text(text,256,replay_name_format,replay->body->player);
    tm date;
    _localtime64_s(&date,&replay->body->time);
    text+=format_text(text,256,replay_date_format,date.tm_year%100,date.tm_mon+1,date.tm_mday,date.tm_hour,date.tm_min);
    text+=format_text(text,256,replay_character_format,replay_characters[replay->body->characterBase+replay->body->characterOffset]);
    text+=format_text(text,256,replay_rank_format,replay_ranks[replay->body->rank]);
    if(replay->body->stageStatus>7)text+=format_text(text,256,first==7?replay_extra_clear:replay_all_clear);
    else if(first==last) {
        if(first==7)text+=format_text(text,256,replay_extra_stage);
        else text+=format_text(text,256,replay_stage_format,first);
    }else text+=format_text(text,256,replay_stage_range,first,last);
    text+=format_text(text,256,replay_score_format,replay->body->score);
    text+=format_text(text,256,replay_slow_format,static_cast<double>(replay->body->slowRate));
    ++text;
    unsigned length=static_cast<unsigned>(text-reinterpret_cast<char*>(user));
    if(length%4)length+=4-length%4;
    user->length=length;
    capture_write(user,length);
    std::memset(user,0,0xffff);
    user->tag=0x52455355;user->kind=1;
    text=user->text;
    text+=format_text(text,256,replay_comment);++text;
    length=static_cast<unsigned>(text-reinterpret_cast<char*>(user));
    if(length%4)length+=4-length%4;
    user->length=length;
    capture_write(user,length);
    {
        std::lock_guard<StorageLock> hold(allocation_guard);
        std::free(user);
    }
    {
        std::lock_guard<Lock> hold(read_guard);
        if(capture_file!=(void*)-1)file_api::CloseHandle(capture_file);
    }
    _chdir(restoreDirectory);
    replay->flags|=1;
    return 0;
}
