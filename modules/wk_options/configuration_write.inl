#include <direct.h>
#include <cstring>
#include "resource_log.h"
#include "options.h"
static_assert(sizeof(ConfigurationRecord)==256);
extern "C" {
extern ConfigurationRecord configuration_record;
extern char captureDirectory[4096],restoreDirectory[4096];
extern const char fixed_write_open_error[],fixed_write_short_error[],fixed_write_success[];
extern const char config_file_name[],config_error_name[],config_error_format[],config_path_file[];
extern const char log_separator[];
extern const wchar_t log_title[];
}
namespace file_api {
extern "C" __declspec(dllimport) int __stdcall MessageBoxW(void*,const wchar_t*,const wchar_t*,unsigned);
}
int write_configuration_file(const char *name,const void *data,unsigned length) {
    std::lock_guard<Lock> hold(read_guard);
    wchar_t path[261]={};
    file_api::MultiByteToWideChar(932,0,name,-1,path,260);
    auto *file=file_api::CreateFileW(path,0x40000000,1,nullptr,2,0x80,nullptr);
    if(file==(void*)-1) {
        wchar_t *message=nullptr;
        file_api::FormatMessageW(0x1300,nullptr,file_api::GetLastError(),0x400,reinterpret_cast<wchar_t*>(&message),0,nullptr);
        trace_capture_output(fixed_write_open_error,name,message);
        file_api::LocalFree(message);
        return -1;
    }
    unsigned long written;
    file_api::WriteFile(file,data,length,&written,nullptr);
    if(written!=length) {
        file_api::CloseHandle(file);
        trace_capture_output(fixed_write_short_error,name);
        return -2;
    }
    file_api::CloseHandle(file);
    trace_capture_output(fixed_write_success,name);
    return 0;
}
__declspec(dllexport) void __cdecl show_resource_log() {
    wchar_t wide[8000];
    if(!resource_log.text.empty()) {
        report_resource_failure(&resource_log,log_separator);
        if(resource_log.dirty) {
            file_api::MultiByteToWideChar(932,0,resource_log.text.c_str(),-1,wide,8000);
            file_api::MessageBoxW(nullptr,wide,log_title,0x10);
        }
    }
}
__declspec(dllexport) int __cdecl save_configuration() {
    _chdir(captureDirectory);
    if(write_configuration_file(config_file_name,&configuration_record,sizeof configuration_record)) {
        note_resource_failure(&resource_log,config_error_format,config_error_name);
        _chdir(restoreDirectory);
        return -1;
    }
    _chdir(restoreDirectory);
    return 0;
}
__declspec(dllexport) int __fastcall write_configuration_at_directory(const ConfigurationRecord *record) {
    char path[4096];
    strcpy_s(path,sizeof path,captureDirectory);
    strcat_s(path,sizeof path,config_path_file);
    return write_configuration_file(path,record,sizeof *record);
}
