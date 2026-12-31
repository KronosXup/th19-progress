inline void invalidate_card_bank(LinkPair& list,const int* file){
    auto*p=list.head;
    while(p){
        auto* next=p->edges.next;
        auto* object=p->object;
        if(object->file==*file||object->other_file==*file)object->state=1;
        p=next;
    }
}
void Manager::support_4cb550(const int* file){
    if(file)
        for(int i=0;i<2;++i){
            invalidate_card_bank(sets[i].first,file);
            invalidate_card_bank(sets[i].second,file);
        }
}
struct NetworkInputRecord {
    u8 prefix[0xa4],payload[0x24b],after_payload,checksum,post[32];
    __declspec(dllexport) u8 network_checksum() const;
};
u8 NetworkInputRecord::network_checksum() const {
    u8 sum=0;
    for(int at=reinterpret_cast<int>(payload),end=reinterpret_cast<int>(payload+sizeof(payload));at<end;++at)
        sum+=*reinterpret_cast<const u8*>(at);
    return sum;
}
struct CardNetworkWorld {u8 before_record[0x2e868]; NetworkInputRecord record;};
extern "C" {
extern CardNetworkWorld* card_network_world;
extern int checksum_error;
extern void (__cdecl* restore_card_record)(AbilityInf*,int);
}
__declspec(noinline) void AbilityInf::restore_card(int id,int){restore_card_record(this,id);}
void AbilityInf::support_4de2f0(int recheck,const int* saved){
    for(auto* p=root.next;p;){
        auto* card=p->receiver;
        p=p->next;
        release_card(card);
    }
    Manager* pool=animation;
    root.sentinel=this;
    root.previous=nullptr;
    root.next=nullptr;
    root.owner=nullptr;
    list_count=0;
    counts[0]=0; counts[1]=0; counts[2]=0; special_count=0;
    strip_scale=1.f;
    selected=nullptr;
    Bank* resource=pool->resources[58];
    pool->support_4cb550(resource?&resource->number:nullptr);
    main_icon.dispose();
    pool=animation;
    main_icon.v=0;
    Handle* icons=small_icons;
    int n=64;
    do {CardMenu::discard(*icons,pool);++icons;}while(--n);
    icons=strip;n=256;
    do {CardMenu::discard(*icons,pool);++icons;}while(--n);
    for(int i=0;i<16;++i)card_counters[i]=0;
    for(int i=0;i<39;++i)restore_state.cards[i]=0;
    if(recheck){
        if(!saved){
            auto* world=card_network_world;
            for(int i=0;;++i){
                if(world->record.network_checksum()!=world->record.checksum)checksum_error=-2;
                if(i>=1)break;
            }
        }else{
            for(int i=0;;++i){
                auto* world=card_network_world;
                if(world->record.network_checksum()!=world->record.checksum)checksum_error=-2;
                if(i>=1)break;
                restore_card(saved[i],0);
            }
        }
    }
}
