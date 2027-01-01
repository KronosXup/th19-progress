#include "vars.h"
#include "task_owner.h"
#include "arena.inl"
#include "bounded.h"
#include "file_source.h"
#include "resource_owner.inl"
#include <cstdio>
#include <cstdarg>
#include <direct.h>
struct TriggerChoice {int index;unsigned pad0;int marker;unsigned pad1;int counter;};
extern "C" {extern TriggerChoice cfg_global;}
#include "replay_type.inl"
struct Store { static unsigned char *read(const char*path,unsigned*size,int from_archive); };
extern "C" {
extern char captureDirectory[4096],restoreDirectory[4096];
__declspec(dllexport) int __cdecl format_snapshot(char *dst,unsigned count,const char *fmt,...);
__declspec(dllexport) int __fastcall path_exists(const char*);
}
extern "C" {
unsigned char* decrypt_payload(unsigned char*,int,unsigned char,unsigned char,int,int);
unsigned char* decompress_payload(const unsigned char*,int,unsigned char*,unsigned);
int __cdecl resource_vformat(char*,unsigned,const char*,_locale_t,va_list);
}
#include "task_owner.h"
void TaskLink::unlink() {
    if(owner)owner->erase(this);
    else detach();
}
void TaskQueue::remove(FrameTask *e) {
    if(!e)return;
    auto *item=update.link.find(e);
    if(!item)item=draw.link.find(e);
    if(!item)return;
    if(current==item)current=item->next;
    if(!item->prev)return;
    item->unlink();
    e->update=nullptr;
    if(e->flags&1) {
        e->on_add=nullptr;
        e->auxiliary=nullptr;
        return_storage(e);
    }
}
extern "C" Lock capture_guard;
#include "file_source.h"
#include "lock_ops.h"
#include <cstring>
#include <cstdlib>
namespace file_api {
extern "C" {
__declspec(dllimport) int __stdcall WriteFile(void*,const void*,unsigned long,unsigned long*,void*);
__declspec(dllimport) unsigned long __stdcall GetLastError();
__declspec(dllimport) unsigned long __stdcall FormatMessageW(unsigned long,const void*,unsigned long,unsigned long,wchar_t*,unsigned long,void*);
__declspec(dllimport) void* __stdcall LocalFree(void*);
}
}
extern "C" {
void *capture_file=(void*)-1;
extern const char capture_error_format[]="error : %s write error %s\r\n";
extern const char capture_open_format[]="%s open ...\r\n";
void __cdecl trace_capture_output(const char*,...);
__declspec(dllexport) int __fastcall capture_write(const void *data,unsigned size){
    std::lock_guard<Lock> lock(read_guard);
    if(capture_file==(void*)-1) return -1;
    unsigned long written;
    file_api::WriteFile(capture_file,data,size,&written,nullptr);
    if (size!=written) {
        file_api::CloseHandle(capture_file);
        return -2;
    }
    return 0;
}
__declspec(dllexport) int __fastcall capture_open(const char *name){
    std::lock_guard<Lock> lock(read_guard);
    wchar_t path[261]={};
    file_api::MultiByteToWideChar(932,0,name,-1,path,260);
    capture_file=file_api::CreateFileW(path,0x40000000,1,nullptr,2,0x80,nullptr);
    if(capture_file==(void*)-1){
        wchar_t *message=nullptr;
        file_api::FormatMessageW(0x1300,nullptr,file_api::GetLastError(),0x400,reinterpret_cast<wchar_t*>(&message),0,nullptr);
        trace_capture_output(capture_error_format,name,message);
        file_api::LocalFree(message);
        return -1;
    }
    trace_capture_output(capture_open_format,name);
    return 0;
}
}

extern "C" {
int __cdecl format_snapshot(char *dst,unsigned count,const char *fmt,...){
    va_list ap;va_start(ap,fmt);int result=resource_vformat(dst,count,fmt,nullptr,ap);va_end(ap);return result;
}
int __fastcall path_exists(const char *name){
    std::lock_guard<Lock> lock(read_guard);
    wchar_t path[261]={};
    file_api::MultiByteToWideChar(932,0,name,-1,path,260);
    auto handle=file_api::CreateFileW(path,0x80000000,1,nullptr,3,0x08000080,nullptr);
    if(handle!=(void*)-1){file_api::CloseHandle(handle);return 1;}
    return 0;
}
}
#include "replay_load.inl"
#include "lifecycle.inl"

#include "record.h"
u8 NetworkInputRecord::network_checksum() const {
    u8 sum=0;
    for(int at=reinterpret_cast<int>(data()),end=reinterpret_cast<int>(&after_payload);at<end;++at)sum+=*reinterpret_cast<const u8 *>(at);
    return sum;
}

#include "score_archive.inl"
