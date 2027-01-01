#include <algorithm>
#include <cstring>
#include "file_source.h"
extern "C" {
unsigned char archive_cipher_scratch[0x8000];
unsigned char archive_sliding_window[0x2000];

unsigned char* encrypt_payload(unsigned char* data,int size,unsigned char key,unsigned char step,int block,int limit) {
    int tail=size%block;
    unsigned char *source=archive_cipher_scratch;
    int copy=limit;
    if(copy>size)copy=size;
    if(tail>=block/4)tail=0;
    int remaining=(size&~1)-tail;
    auto *destination=data;
    std::memmove(source,data,copy);
    while(remaining>0 && limit>0) {
        int length=remaining;
        if(length>=block)length=block;
        source+=length;
        auto *p=source-1;
        int count=(length+1)/2;
        while(count>0) {
            *destination++=*p^key;
            p-=2;
            key+=step;
            --count;
        }
        p=source-2;
        count=length/2;
        while(count>0) {
            *destination++=*p^key;
            p-=2;
            key+=step;
            --count;
        }
        remaining-=length;
        limit-=length;
    }
    return data;
}
unsigned char* decrypt_payload(unsigned char* data,int size,unsigned char key,unsigned char step,int block,int limit) {
    int tail=size%block;
    if (tail>=block/4) tail=0;
    int remaining=(size&~1)-tail;
    std::memmove(archive_cipher_scratch,data,std::min(size,limit));
    auto *destination=data;
    const auto *source=archive_cipher_scratch;
    while (remaining>0 && limit>0) {
        const int length=std::min(remaining,block);
        destination+=length;
        for (int i=length-1;i>=0;i-=2) {
            destination[i-length]=*source++^key;
            key+=step;
        }
        for (int i=length-2;i>=0;i-=2) {
            destination[i-length]=*source++^key;
            key+=step;
        }
        remaining-=length;
        limit-=length;
    }
    return data;
}
unsigned char *decompress_payload(const unsigned char *data,int encoded,unsigned char *out,unsigned decoded) {
    if (!out) {
        out=static_cast<unsigned char*>(allocate_resource_bytes(decoded,nullptr));
        if (!out) return nullptr;
    }
    unsigned char *destination=out;
    unsigned mask=0x80, byte=0;
    int offset=0, position=1;
    auto field=[&](unsigned width) {
        unsigned bits=0;
        while (width--) {
            if(mask==0x80) {
                byte=data[offset];
                if(offset<encoded) ++offset;
                else byte=0;
            }
            bits=(bits<<1)|((byte&mask)!=0);
            mask>>=1;
            if(!mask)mask=0x80;
        }
        return bits;
    };
    for (;;) {
        if (field(1)) {
            unsigned char ch=static_cast<unsigned char>(field(8));
            *destination++=ch;
            archive_sliding_window[position]=ch;
            position=(position+1)&0x1fff;
        } else {
            unsigned from=field(13);
            if (!from) break;
            unsigned length=field(4)+3;
            for (unsigned i=0;i<length;++i) {
                unsigned char ch=archive_sliding_window[(from+i)&0x1fff];
                *destination++=ch;
                archive_sliding_window[position]=ch;
                position=(position+1)&0x1fff;
            }
        }
    }
    return out;
}
}
