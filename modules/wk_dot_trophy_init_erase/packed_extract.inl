#include "file_source.h"
#include <cstring>
extern "C" unsigned char *decrypt_payload(unsigned char*,int,unsigned char,unsigned char,int,int);
extern "C" unsigned char *decompress_payload(const unsigned char*,int,unsigned char*,unsigned);
extern "C" void __cdecl trace_packed_archive(const char*,...);
struct CipherSet {unsigned char key,step,kind;int block,limit;};
static_assert(sizeof(CipherSet)==12);
extern "C" const CipherSet archive_cipher_sets[] = {
  {0x1b,0x73,0xaa,0x100,0x3800},{0x12,0x43,0xff,0x200,0x3e00},
  {0x35,0x79,0x11,0x400,0x3c00},{0x03,0x91,0xdd,0x80,0x6400},
  {0xab,0xdc,0xee,0x80,0x7000},{0x51,0x9e,0xbb,0x100,0x4000},
  {0xc1,0x15,0xcc,0x400,0x2c00},{0x99,0x7d,0x77,0x80,0x4400}
};
PackedEntry *PackedStore::find_entry(const char *name) const {return lookup(name);}
unsigned char *PackedStore::extract(const char *name,void *out) {
    if(!compressed)return nullptr;
    auto *entry=find_entry(name);
    unsigned char *input=nullptr;
    if(entry) {
        int encoded=static_cast<int>(entry[1].offset-entry->offset);
        unsigned decoded=entry->decoded_size;
        input=(encoded==decoded && out)?static_cast<unsigned char*>(out):static_cast<unsigned char*>(
            allocate_resource_bytes(encoded,reinterpret_cast<const char*>(&compressed)));
        if(input && compressed->seek(entry->offset,0) && compressed->read(input,encoded)) {
            unsigned char sum=0;
            for(const char *letter=entry->name;*letter;++letter)sum+=*letter;
            const auto &scheme=archive_cipher_sets[sum&7];
            decrypt_payload(input,encoded,scheme.key,scheme.step,scheme.block,scheme.limit);
            auto *result=(encoded==decoded)? input : decompress_payload(input,encoded,static_cast<unsigned char*>(out),decoded);
            if(input!=out)free_resource_bytes(input);
            return result;
        }
    }
    trace_packed_archive("info : %s error\r\n",metadata);
    if(input)free_resource_bytes(input);
    return nullptr;
}
