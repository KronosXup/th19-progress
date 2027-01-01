#include "file_source.h"
#include "lock_ops.h"
#include <cstdlib>
#include <cstring>
#include <cwchar>
using namespace file_api;
namespace file_api {
extern "C" {
__declspec(dllimport) unsigned long __stdcall SetFilePointer(void*,long,long*,unsigned long);
__declspec(dllimport) int __stdcall WriteFile(void*,const void*,unsigned long,unsigned long*,void*);
__declspec(dllimport) unsigned long __stdcall GetModuleFileNameW(void*,wchar_t*,unsigned long);
__declspec(dllimport) void *__stdcall FindResourceW(void*,const wchar_t*,const wchar_t*);
__declspec(dllimport) void *__stdcall LoadResource(void*,void*);
__declspec(dllimport) void *__stdcall LockResource(void*);
__declspec(dllimport) unsigned long __stdcall SizeofResource(void*,void*);
__declspec(dllimport) int __stdcall FreeResource(void*);
}
}
extern "C" {
PackedStore archive_registry[20];
int archive_registry_count;
}
PackedStore *findArchiveForResource(const char *filename) {
    const char *name=std::strchr(filename,'/');
    const char *part=name ? name+1:filename;
    int prefix=static_cast<int>(part-filename);
    char archive_name[260];
    strcpy_s(archive_name,260,filename);
    if (prefix>0) strcpy_s(archive_name+prefix-1,260,".dat");
    auto *entry=archive_registry;
    for(int i=0;i<archive_registry_count;++i,++entry)
        if (std::strcmp(entry->metadata,archive_name)==0) return entry;
    return nullptr;
}
static inline const char *file_basename(const char *name) {
    const char *slash=std::strchr(name,'/');
    return slash?slash+1:name;
}
namespace Pbg {
bool File::open(const char *name,const char *mode) {
    int append=0;
    unsigned creation=0;
    close();
    while (*mode) {
        if (*mode=='r') { access=0x80000000; creation=3; break; }
        else if (*mode=='a') { append=1; access=0x40000000; creation=4; break; }
        ++mode;
    }
    if (!*mode) return false;
    wchar_t local[260]={};
    wchar_t filename[260];
    MultiByteToWideChar(932,0,name,-1,local,260);
    if(std::wcschr(local,L':')) wcscpy_s(filename,260,local);
    else {
        GetModuleFileNameW(nullptr,filename,260);
        wchar_t *part=std::wcsrchr(filename,L'\\');
        if(!part)wcscpy_s(filename,260,L"");
        else part[1]=0;
        wcscat_s(filename,260,local);
    }
    handle=CreateFileW(filename,access,1,nullptr,creation,0x08000080,nullptr);
    if(handle==reinterpret_cast<void*>(-1))return false;
    if(append)SetFilePointer(handle,0,nullptr,2);
    return true;
}
void File::close() {
    if(handle==reinterpret_cast<void*>(-1))return;
    CloseHandle(handle);
    handle=reinterpret_cast<void*>(-1);access=0;
}
inline unsigned File::read(void *out,unsigned count) {
    unsigned long actual=0;
    if(access!=0x80000000)return 0;
    ReadFile(handle,out,count,&actual,nullptr);
    return actual;
}
bool File::write(const void *in,unsigned count) {
    unsigned long actual=0;
    if(access!=0x40000000)return false;
    WriteFile(handle,in,count,&actual,nullptr);
    return count==actual;
}
inline unsigned File::tell(){return handle==reinterpret_cast<void*>(-1)?0:SetFilePointer(handle,0,nullptr,1);}
inline unsigned File::size(){return handle==reinterpret_cast<void*>(-1)?0:GetFileSize(handle,nullptr);}
inline bool File::seek(int offset,int origin) {
    if(handle==reinterpret_cast<void*>(-1))return false;
    SetFilePointer(handle,offset,nullptr,origin);
    return true;
}
inline File::~File() {
    if(handle!=reinterpret_cast<void*>(-1)) {
        CloseHandle(handle);
        handle=reinterpret_cast<void*>(-1);access=0;
    }
}
}
static inline unsigned char *read_file_contents(Pbg::IFile &stream,unsigned total) {
    unsigned length=stream.size();
    if(length>total)return nullptr;
    auto *data=static_cast<unsigned char*>(allocate_resource_bytes(length,nullptr));
    if(!data)return nullptr;
    unsigned pos=stream.tell();
    if(!stream.seek(pos,0))return nullptr;
    if(!stream.read(data,length)) {free_resource_bytes(data);return nullptr;}
    stream.seek(pos,0);
    return data;
}
unsigned char *readFileOrArchive(const char *name) {
    if(auto *archive=findArchiveForResource(name))return archive->extract(file_basename(name),nullptr);
    Pbg::File file;
    file.open(name,"r");
    unsigned total=file.size();
    if(file.access!=0x80000000)return nullptr;
    return read_file_contents(file,total);
}
namespace Pbg {
bool MemFile::open(const char* path,const char*) {
    data=readFileOrArchive(path);
    unsigned loaded_length;
    if(auto *archive=findArchiveForResource(path))loaded_length=archive->size_of(file_basename(path));
    else {File f;f.open(path,"r");loaded_length=f.size();}
    current=data;
    length=loaded_length;
    return data!=nullptr;
}
void MemFile::close() {
    auto *owned=data;
    if(owned) {std::lock_guard<Lock> lock(allocation_guard);std::free(owned);}
    data=nullptr;length=0;current=nullptr;
}
unsigned MemFile::read(void *out,unsigned request) {
    const unsigned available=static_cast<unsigned>(data+length-current);
    if(available>=request) {
        std::memmove(out,current,request);
        current+=request;
        return request;
    }
    if(available) {
        std::memmove(out,current,available);
        current+=available;
        return available;
    }
    return 0;
}
bool MemFile::write(const void*,unsigned){return false;}
unsigned MemFile::tell(){return static_cast<unsigned>(current-data);}
unsigned MemFile::size(){return length;}
bool MemFile::seek(int offset,int origin) {
    unsigned char *target=nullptr;
    switch(origin) {
    case 0:
        if(offset<0 || static_cast<unsigned>(offset)>=length)return false;
        target=data;
        break;
    case 1:
        if(static_cast<int>(data+length-current)<=offset)return false;
        target=current;
        break;
    case 2:
        if(offset>0 || static_cast<unsigned>(-offset)>=length)return false;
        target=data+length;
        break;
    default:return false;
    }
    current=target+offset;return true;
}
MemFile::~MemFile() {
    auto *owned=data;
    if(owned) {std::lock_guard<Lock> lock(allocation_guard);std::free(owned);}
    data=nullptr;length=0;current=nullptr;
}
}

unsigned fileOrArchiveSize(const char *name) {
    if(auto *archive=findArchiveForResource(name))return archive->size_of(file_basename(name));
    Pbg::File file;
    file.open(name,"r");
    return file.size();
}
namespace Pbg {
bool ResFile::open(const char *name,const char*) {
    close();
    wchar_t resource_name[261]={};
    MultiByteToWideChar(932,0,name,-1,resource_name,260);
    void *resource=FindResourceW(nullptr,resource_name,reinterpret_cast<const wchar_t*>(10));
    if(resource) {
        void *loaded=LoadResource(nullptr,resource);
        if(loaded) {
            void *bytes=LockResource(loaded);
            if(bytes) {
                length=SizeofResource(nullptr,resource);
                data=static_cast<unsigned char*>(allocate_resource_bytes(length,nullptr));
                if(data) {
                    std::memmove(data,bytes,length);
                    current=data;
                    FreeResource(loaded);
                    return true;
                }
            }
        }
    }
    close();
    return true;
}
ResFile::~ResFile() {}
}
