struct ReplayArchiveHeader {
    unsigned magic;
    unsigned short version;
    u8 unknown[0x1c-6];
    unsigned encodedSize,decodedSize;
};
static_assert(sizeof(ReplayArchiveHeader)==0x24);
struct ReplayBodyHeader {
    u8 prefix[0x124];int stages;u8 tail[0x140-0x128];
};
static_assert(sizeof(ReplayBodyHeader)==0x140);
struct TimingSeries {
    int stage;
    unsigned unknown,recordCount,recordBytes;
    int gridX,gridY,focused;
    int timing(int i) const {
        int result;
        std::memcpy(&result,reinterpret_cast<const u8*>(this)+0x1c+sizeof(int)*i,sizeof(result));
        return result;
    }
};
struct ReplayEvent {
    u8 contents[0x18a4];
    Hook<ReplayEvent> link;
};
struct ReplayChannel {
    u8 *records,*recordCursor,*afterInputs,*inputCursor;
    TimingSeries *series;
    unsigned flags;
    Hook<ReplayChannel> link;
    ReplayChannel();
    ~ReplayChannel() noexcept;
};
struct ReplayEventList : Hook<ReplayEvent> {
    ReplayEventList() noexcept {
        object=nullptr;edges.next=nullptr;edges.prev=nullptr;owner=nullptr;
    }
};
class ReplayInf : public TaskInf {
public:
    int mode,unknown14;
    ReplayArchiveHeader *archive;
    ReplayBodyHeader *body;
    void *stageOwned[7];
    ReplayEventList lists[7];
    unsigned queueIndex,queueSize;
    ReplayChannel channels[7];
    u8 *decoded;
    u8 status;u8 reserved1d1[3];
    int tickCounter;
    FrameTask *auxTask;
    int currentStage;
    unsigned flags;
    char filename[256];
    ReplayInf();
    ~ReplayInf() noexcept override;
    void activate() override;
    void deactivate() override;
    __declspec(dllexport) int load(const char*);
};
static_assert(sizeof(ReplayInf)==0x2e4 && sizeof(ReplayChannel)==0x28 && __builtin_offsetof(ReplayInf,archive)==0x18 && __builtin_offsetof(ReplayInf,body)==0x1c && __builtin_offsetof(ReplayInf,stageOwned)==0x20 && __builtin_offsetof(ReplayInf,lists)==0x3c && __builtin_offsetof(ReplayInf,channels)==0xb4 && __builtin_offsetof(ReplayInf,decoded)==0x1cc && __builtin_offsetof(ReplayInf,auxTask)==0x1d8 && __builtin_offsetof(ReplayInf,filename)==0x1e4 && __builtin_offsetof(ReplayChannel,series)==0x10 && __builtin_offsetof(ReplayChannel,link)==0x18 && __builtin_offsetof(ReplayEvent,link)==0x18a4);
extern "C" ReplayInf *timing_replay;
