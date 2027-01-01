#include "file_source.h"
#include <cstring>
using namespace file_api;
extern "C" void __cdecl trace_file_read(const char*,...);
unsigned char *Store::read(const char *path,unsigned *size,int mode) {
    ScopedLock lock(read_guard);
    if (!mode) {
        const char *next=std::strrchr(path,'\\');
        if (next) ++next; else next=path;
        const char *name=std::strrchr(next,'/');
        if (name) ++name; else name=path;
        unsigned length=packed_store.size_of(name);
        if (size) *size=length;
        if (!length) return nullptr;
        trace_file_read("%s Decode ... \r\n",name);
        auto *data=static_cast<unsigned char*>(allocate_resource_bytes(length,name));
        if (!data) return nullptr;
        packed_store.extract(name,data);
        return data;
    }
    trace_file_read("%s Load ... \r\n",path);
    wchar_t filename[261]={};
    MultiByteToWideChar(932,0,path,-1,filename,256);
    void *file=CreateFileW(filename,0x80000000,1,nullptr,3,0x08000080,nullptr);
    if (file==reinterpret_cast<void*>(-1)) {
        trace_file_read("error : %s is not found.\r\n",path);
        return nullptr;
    }
    unsigned long length=GetFileSize(file,nullptr);
    auto *data=static_cast<unsigned char*>(allocate_resource_bytes(length,path));
    if (!data) {
        trace_file_read("error : %s allocation error.\r\n",path);
        CloseHandle(file);
        return nullptr;
    }
    ReadFile(file,data,length,&length,nullptr);
    if (size) *size=length;
    CloseHandle(file);
    return data;
}
