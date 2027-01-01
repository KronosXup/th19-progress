#pragma once
#include "arena.h"
#include <cstring>
#include "pbg_stream.h"
struct PackedEntry {
    char *name;
    unsigned offset, decoded_size, attributes;
    PackedEntry() noexcept;
    ~PackedEntry();
};
struct PackedStore {
    PackedEntry *entries;
    int count;
    char *metadata;
    Pbg::IFile *compressed;
    void close();
    ~PackedStore();
    unsigned size_of(const char *name) const;
    inline PackedEntry *lookup(const char *key) const {
        auto *entry=entries;
        if (entry)
            for (int n=count;n>0;--n,++entry)
                if (!_stricmp(key,entry->name)) return entry;
        return nullptr;
    }
    PackedEntry *find_entry(const char*) const;
    unsigned char *extract(const char *name, void *data);
};
static_assert(sizeof(PackedEntry)==16 && __builtin_offsetof(PackedEntry,decoded_size)==8);
extern "C" {
extern PackedStore packed_store;
extern Lock read_guard;
__declspec(dllexport) void __stdcall free_resource_bytes(void *);
__declspec(dllexport) void *__stdcall allocate_resource_bytes(unsigned,const char*);
}
namespace file_api {
extern "C" {
__declspec(dllimport) int __stdcall MultiByteToWideChar(unsigned,unsigned long,const char*,int,wchar_t*,int);
__declspec(dllimport) void *__stdcall CreateFileW(const wchar_t*,unsigned long,unsigned long,void*,unsigned long,unsigned long,void*);
__declspec(dllimport) unsigned long __stdcall GetFileSize(void*,unsigned long*);
__declspec(dllimport) int __stdcall ReadFile(void*,void*,unsigned long,unsigned long*,void*);
__declspec(dllimport) int __stdcall CloseHandle(void*);
}
}
