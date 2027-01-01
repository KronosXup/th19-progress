#include "vars.h"
#include "arena.h"
#include "file_source.h"
#include "lock_ops.h"
#include "task_owner.h"
#include "avatar_replay.h"
#include <intrin.h>
#include <cstdlib>
#include <cstring>
struct TriggerChoice {int index;unsigned pad0;int marker;unsigned pad1;int counter;};
struct ReplayControlState {unsigned first[2],middle[4],untouched,tail;};
extern "C" {
StorageLock allocation_guard; Lock chain_lock,capture_guard; TaskQueue *chain_manager;
TriggerChoice cfg_global; DropSide drop_sides[2]; class ReplayInf *timing_replay;
char captureDirectory[4096],restoreDirectory[4096];
unsigned runtime_file_flags;
extern const char replay_file_pattern[]="replay/%s";
unsigned replay_input_history[32],replay_repeat_history[32];ReplayControlState replay_control_state;unsigned replay_control_snapshot[0x29a];
// Historical diagnostic output boundary retained from 378; no actual file/console output is claimed.
void __cdecl trace_capture_output(const char*,...){}
}
// Genuine distinct mode1 unresolved boundary retained explicitly; test does not enter.
void AvatarMotion::rebuildReplayState(int){__fastfail(7);}
#include "file_service.inl"
PackedEntry::PackedEntry() noexcept : name(nullptr), offset(0), decoded_size(0), attributes(0) {}
PackedEntry::~PackedEntry() {
    auto *owned=name;
    if (owned) {
        {
            std::lock_guard<Lock> lock(allocation_guard);
            std::free(owned);
        }
        name=nullptr;
    }
}
char *__stdcall duplicate_archive_name(const char *source) {
    auto *copy=static_cast<char*>(allocate_resource_bytes(std::strlen(source)+1,nullptr));
    if (copy) strcpy_s(copy,std::strlen(source)+1,source);
    return copy;
}
#include "directory_parse.h"
PackedEntry *__stdcall parse_directory(const char *data,int count,unsigned end) { return parse_archive_entries(data,count,end); }

