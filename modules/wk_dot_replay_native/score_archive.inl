struct ScoreChunkHeader {
    unsigned short tag,version;
    unsigned checksum,length;
    __declspec(dllexport) unsigned sum(int total) const;
};
unsigned ScoreChunkHeader::sum(int total) const {
    const u8 *data=reinterpret_cast<const u8*>(this)+8;
    int bytes=total-8;
    unsigned result=0;
    for(int i=0;i<bytes;++i)result+=data[i];
    return result;
}
struct ScoreFileHeader {
    unsigned magic,unknown;
    unsigned short version,reserved;
    unsigned options,encoded,decoded;
};
static_assert(sizeof(ScoreFileHeader)==24);
struct ScoreContainer {
    ScoreFileHeader *encoded;
    u8 *decoded;
    u8 scores[0x2e860];
    NetworkInputRecord record;
};
static_assert(__builtin_offsetof(ScoreContainer,scores)==8 && __builtin_offsetof(ScoreContainer,record)==0x2e868);
__declspec(dllexport) int __stdcall load_score_archive(ScoreContainer *owner) {
    auto *file=owner->encoded;
    if(file) {
        if(file->magic==0x54483139 && file->version==2) {
            decrypt_payload(reinterpret_cast<u8*>(file+1),file->encoded,0xac,0x35,0x10,file->encoded);
            file=owner->encoded;
            owner->decoded=static_cast<u8*>(allocate_resource_bytes(file->decoded*4,nullptr));
            decompress_payload(reinterpret_cast<const u8*>(file+1),owner->encoded->encoded,owner->decoded,owner->encoded->decoded);
            auto *chunk=reinterpret_cast<ScoreChunkHeader*>(owner->decoded);
            int remaining=owner->encoded->decoded;
            while(remaining>0) {
                if(chunk->tag==0x5243) {
                    if(chunk->version==3 && chunk->sum(0x2538)==chunk->checksum && chunk->length==0x2538) {
                        const unsigned index=reinterpret_cast<const unsigned*>(chunk)[3];
                        std::memmove(owner->scores+index*0x2538,chunk,0x2538);
                    }
                }else if(chunk->tag==0x5453) {
                    if(chunk->version==4 && chunk->sum(0x318)==chunk->checksum && chunk->length==0x318) {
                        auto *record=reinterpret_cast<const NetworkInputRecord*>(chunk);
                        if(record->network_checksum()==record->checksum)std::memcpy(&owner->record,record,0x318);
                    }
                }else break;
                remaining-=chunk->length;
                if(remaining<0)break;
                chunk=reinterpret_cast<ScoreChunkHeader*>(reinterpret_cast<u8*>(chunk)+chunk->length);
            }
            return 0;
        }
        {
            std::lock_guard<Lock> guard(allocation_guard);
            std::free(file);
        }
        owner->encoded=nullptr;
    }
    owner->encoded=static_cast<ScoreFileHeader*>(allocate_resource_bytes(sizeof(ScoreFileHeader),nullptr));
    std::memset(owner->encoded,0,sizeof(ScoreFileHeader));
    owner->encoded->magic=0x54483139;
    owner->encoded->version=2;
    owner->encoded->options=0x110;
    return 0;
}
