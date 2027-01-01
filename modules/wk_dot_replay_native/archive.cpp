#include "vars.h"
#include "scoped_lock.h"
#include <cstdlib>
#include "file_source.h"
struct Store { static unsigned char *read(const char*path,unsigned*size,int from_archive); };
#include <cstdio>
#include <cstdarg>
extern "C" int __cdecl resource_vformat(char *out,unsigned capacity,const char *fmt,_locale_t loc,va_list ap) {
    return _vsprintf_s_l(out,capacity,fmt,loc,ap);
}
extern "C" void __cdecl trace_archive_open(const char*,...) {}
extern "C" __declspec(noinline) void __cdecl trace_packed_archive(const char*,...) {}

#include "archive_codec.inl"
#include "packed_extract.inl"
#include "pbg_stream.inl"
void PackedStore::close() {
    if (metadata) {
        trace_packed_archive("info : %s close arcfile\r\n",metadata);
        auto *owned=metadata;
        if (owned) {
            std::lock_guard<Lock> lock(allocation_guard);
            std::free(owned);
        }
    }
    metadata=nullptr;
    auto *rows=entries;
    if (rows) {
        std::lock_guard<Lock> lock(allocation_guard);
        delete[] rows;
    }
    entries=nullptr;
    auto *stream=compressed;
    if (stream) {
        stream->~IFile();
        std::lock_guard<Lock> lock(allocation_guard);
        ::operator delete(stream);
    }
    compressed=nullptr;
    count=0;
}
PackedStore::~PackedStore() { close(); }


#include "file_source.inl"
extern "C" __declspec(noinline) void __cdecl trace_file_read(const char*,...) {}

