#include <direct.h>
#include <cstring>
struct ScoreChunkHeader {
    unsigned short tag,version;
    unsigned checksum,length;
    __declspec(dllexport) unsigned sum(int total) const;
};
unsigned ScoreChunkHeader::sum(int total) const {
    const unsigned char *data=reinterpret_cast<const unsigned char*>(this)+8;
    int bytes=total-8;
    unsigned result=0;
    for(int i=0;i<bytes;++i)result+=data[i];
    return result;
}
struct ScoreFileHeader {
    unsigned magic,total;
    unsigned short version,reserved;
    unsigned options,encoded,decoded;
};
struct ScoreChunk {
    ScoreChunkHeader header;
    unsigned index;
    unsigned char data[0x2538-16];
};
struct ScoreProfile {
    ScoreChunkHeader header;
    unsigned char fields[0x318-12];
};
struct ScoreContainer {
    ScoreFileHeader *encoded;
    unsigned char *decoded;
    ScoreChunk scores[20];
    ScoreProfile record;
};
static_assert(sizeof(ScoreChunk)==0x2538 && sizeof(ScoreProfile)==0x318 && sizeof(ScoreFileHeader)==24);
static_assert(__builtin_offsetof(ScoreContainer,record)==0x2e868);
struct ResourceLog;
extern "C" {
extern char captureDirectory[4096],restoreDirectory[4096];
extern int record_status;
extern ResourceLog resource_log;
extern const char score_write_failure[];
int __fastcall capture_open(const char*);
int __fastcall capture_write(const void*,unsigned);
int close_current_file();
}
const char *__cdecl note_resource_failure(ResourceLog*,const char*,...);
__declspec(dllexport) int __stdcall save_score_archive(const char *name,ScoreContainer *owner) {
    if(!owner->encoded || record_status==-2)return -1;
    auto *scratch=static_cast<unsigned char*>(allocate_resource_bytes(0x200000,nullptr));
    if(!scratch)return 0;
    std::memcpy(scratch,owner->encoded,sizeof(ScoreFileHeader));
    unsigned offset=sizeof(ScoreFileHeader);
    for(unsigned index=0;index<20;++index) {
        auto &chunk=owner->scores[index];
        if(chunk.header.tag!=0x5243)continue;
        chunk.index=index;
        chunk.header.checksum=chunk.header.sum(sizeof(ScoreChunk));
        std::memmove(scratch+offset,&chunk,sizeof(ScoreChunk));
        offset+=sizeof(ScoreChunk);
    }
    owner->record.header.checksum=owner->record.header.sum(sizeof(ScoreProfile));
    std::memcpy(scratch+offset,&owner->record,sizeof(ScoreProfile));
    owner->encoded->decoded=offset+sizeof(ScoreProfile)-sizeof(ScoreFileHeader);
    unsigned char *encoded=compress_archive(scratch+sizeof(ScoreFileHeader),owner->encoded->decoded,&owner->encoded->encoded);
    owner->encoded->total=owner->encoded->encoded+sizeof(ScoreFileHeader);
    encrypt_payload(encoded,owner->encoded->encoded,0xac,0x35,0x10,owner->encoded->encoded);
    _chdir(captureDirectory);
    if(capture_open(name)) {
        note_resource_failure(&resource_log,score_write_failure);
        if(encoded)free_resource_bytes(encoded);
        free_resource_bytes(scratch);
        _chdir(restoreDirectory);
        return -1;
    }
    capture_write(owner->encoded,sizeof(ScoreFileHeader));
    capture_write(encoded,owner->encoded->encoded);
    close_current_file();
    if(encoded)free_resource_bytes(encoded);
    _chdir(restoreDirectory);
    free_resource_bytes(scratch);
    return 0;
}
