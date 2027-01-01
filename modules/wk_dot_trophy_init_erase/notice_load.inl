extern "C" {
extern const char preload_already[],preload_finished[],notice_archive_name[],notice_archive_failure[];
void __cdecl trace_archive_open(const char*,...);
__declspec(dllimport) void __stdcall Sleep(unsigned long);
}
#include "resource_log.h"
__declspec(dllexport) Bank *__stdcall support_4ce870(int slot,const char *name) {
    Manager *manager=animation;
    if(manager->resources[slot]) {
        trace_archive_open(preload_already,name);
        return manager->resources[slot];
    }
    Bank *bank=manager->open_bank(slot,name);
    if(!bank)return nullptr;
    bank->blocked=1;
    do {
        if(graphics.preload_flags&0x60)break;
        Sleep(1);
    }while(bank->blocked);
    trace_archive_open(preload_finished,name);
    return bank;
}
__declspec(dllexport) void __cdecl support_536960() {
    Bank *bank=support_4ce870(0x2f,notice_archive_name);
    notice_panel->bank=bank;
    if(!bank) {
        report_resource_failure(&resource_log,notice_archive_failure);
        return;
    }
    graphics.captureThreads[0].stopDetached();
    notice_panel->update->flags|=2;
    notice_panel->draw->flags|=2;
}
