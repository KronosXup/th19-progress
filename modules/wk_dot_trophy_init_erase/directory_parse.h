#pragma once
#include "file_source.h"
#include "lock_ops.h"
#include <cstring>
inline PackedEntry *parse_archive_entries(const char *directory,int count,unsigned end) {
    PackedEntry *entries;
    {
        std::lock_guard<Lock> lock(allocation_guard);
        entries=new PackedEntry[count+1];
    }
    if (!entries) return nullptr;
    auto *cursor=directory;
    for (int index=0;index<count;++index) {
        auto *copy=static_cast<char*>(allocate_resource_bytes(std::strlen(cursor)+1,nullptr));
        if (copy) strcpy_s(copy,std::strlen(cursor)+1,cursor);
        entries[index].name=copy;
        int length=static_cast<int>(std::strlen(cursor))+1;
        int remainder=length%4;
        if(remainder) length+=4-remainder;
        cursor+=length;
        const auto *fields=reinterpret_cast<const unsigned*>(cursor);
        entries[index].offset=fields[0];
        entries[index].decoded_size=fields[1];
        entries[index].attributes=fields[2];
        cursor+=12;
    }
    entries[count].offset=end;
    entries[count].decoded_size=0;
    return entries;
}
