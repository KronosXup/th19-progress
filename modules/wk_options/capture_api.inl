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
extern "C" void __cdecl trace_capture_output(const char*,...);
extern "C" {
void *capture_file=(void*)-1;
extern const char capture_error_format[]="error : %s write error %s\r\n";
extern const char capture_open_format[]="%s open ...\r\n";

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
__declspec(dllexport) int close_current_file() {
    std::lock_guard<Lock> lock(read_guard);
    if(capture_file!=(void*)-1)file_api::CloseHandle(capture_file);
    return 0;
}
}
