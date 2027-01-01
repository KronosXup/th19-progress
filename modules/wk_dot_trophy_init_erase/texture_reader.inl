#include <cstring>
#include <cstdlib>
#include <filesystem>
#include "resource_log.h"
inline Surface::Surface(): texture(nullptr),encoded(nullptr),encoded_bytes(0),bytes_per_pixel(0),info(nullptr),flags(0) {}
extern "C" {
extern const char null_resource[],version_mismatch[],resource_name_format[],texture_missing[];

int __cdecl format_resource_path(char*,const char*,...);

}
struct Store { static unsigned char *read(const char*path,unsigned*size,int from_archive); };

int Manager::support_4ce770(Bank* bank,int index,ResourceChunk* h) {
    if(!h){ note_resource_failure(&resource_log,null_resource); return -1; }
    if(h->version!=8){ note_resource_failure(&resource_log,version_mismatch); return -1; }
    if(!h->has_image){
        const char* name=reinterpret_cast<const char*>(h)+h->name_offset;
        if(*name!='@'){
            char path[260]; unsigned n; unsigned char *file;
            format_resource_path(path,resource_name_format,name);
            file=Store::read(path,&n,1);
            if(!file){ note_resource_failure(&resource_log,texture_missing,name); return -1; }
            bank->targets[index].encoded_bytes=n;
            bank->targets[index].encoded=file;
        }
    }
    return 1;
}

extern "C" {
extern const char archive_name_format[];

extern void *(__cdecl *acquire_resource_array)(unsigned,unsigned,int);
}

int Bank::open_archive(const char* name) {
    char path[260];format_resource_path(path,archive_name_format,name);
    auto* head=reinterpret_cast<ResourceChunk*>(Store::read(path,nullptr,0));
    if (!head) return -1;
    archive=head;
    const std::filesystem::path key(name);
    strcpy_s(key_name, sizeof(key_name), key.filename().string().c_str());
    strcpy_s(key_stem, sizeof(key_stem), key.stem().string().c_str());
    unsigned n=0,total_sprites=0,total_scripts=0;
    for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        ++n;total_sprites+=h->sprite_count;total_scripts+=h->script_count;
        if(!h->next_offset) break;
    }
    texture_count=n;
    Surface *new_targets;
    {
        ScopedLock guard(allocation_guard);
        new_targets=new Surface[n];
    }
    targets=new_targets;
    Entry *new_entries;
    {
        ScopedLock guard(allocation_guard);
        new_entries=new Entry[total_sprites];
    }
    entries=new_entries;
    u8 **new_scripts;
    {
        ScopedLock guard(allocation_guard);
        new_scripts=new u8*[total_scripts];
    }
    scripts=new_scripts;
    template_count=total_scripts;reserved=total_sprites;
    int k=0; for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        if(!h||h->version!=8) {note_resource_failure(&resource_log,h?version_mismatch:null_resource);return 0;}
        if (!h->has_image) {
            const char* file=reinterpret_cast<const char*>(h)+h->name_offset;
            if(*file!='@') {
                char asset[260]; unsigned bytes;format_resource_path(asset,resource_name_format,file);
                auto *payload=Store::read(asset,&bytes,1);
                if(!payload){note_resource_failure(&resource_log,texture_missing,file);return 0;}
                targets[k].encoded_bytes=bytes;targets[k].encoded=payload;
            }
        }
        if(!h->next_offset) break;
        ++k;
    }
    Object *templates;
    {
        ScopedLock guard(allocation_guard);
        templates=new Object[total_scripts];
    }
    originals=templates;return 0;
}

extern "C" {
extern const char network_animation_key[];
extern const char bank_open_format[], bank_full_message[];
void __cdecl trace_archive_open(const char*,...);
extern void (__cdecl *release_loaded_bank_resources)(Bank*);
}

extern "C" void __cdecl discard_table_allocation(void *p) noexcept;
extern "C" void __cdecl discard_template_allocation(void *p, unsigned bytes) noexcept;
static inline void retire_file_users(LinkPair &chain, const int *file) {
    for(Link *n=chain.head;n;) {
        Link *next=n->edges.next;
        Object*o=n->object;
        if(o->file==*file || o->other_file==*file)o->state=1;
        n=next;
    }
}
void Manager::retire_bank_users(const int *file) {
    if(!file)return;
    for(int i=0;i<2;++i) {
        retire_file_users(sets[i].first,file);
        retire_file_users(sets[i].second,file);
    }
}
static inline void free_media_bytes(void *p) {
    if(p) { CreationLock lock(allocation_guard);std::free(p); }
}
template<class T> static inline void discard_table(T* &p) {
    T *owned=p;
    if(owned) { CreationLock lock(allocation_guard);delete[] owned; }
    p=nullptr;
}
void Object::release_template_contents() {
    void *block=buffer;
    if (block) {
        CreationLock lock(allocation_guard);
        std::free(block);
    }
    buffer=nullptr;
    size=0;
    handle.v=0;
    position=-1;
    // A live deferred list is an invalid destruction state; the original stops here.
    if(deferred)
        for (;;) {
        }
}

void Bank::clear() {
    if(!archive)return;
    animation->retire_bank_users(&number);
    for(int i=0;i<texture_count;++i){
        auto &t=targets[i];
        if(t.texture){ t.texture->Release();t.texture=nullptr; }
        if(t.encoded){free_media_bytes(t.encoded);t.encoded=nullptr;}
    }
    discard_table(targets);
    Entry *entry_table=entries;
    if(entry_table) {
        CreationLock lock(allocation_guard);
        delete[] entry_table;
    }
    auto *script_table=scripts;
    entries=nullptr;
    if(script_table) {
        CreationLock lock(allocation_guard);
        delete[] script_table;
    }
    auto *tail=reinterpret_cast<void*>(tail23c);
    scripts=nullptr;
    if(tail) {free_media_bytes(tail);tail23c=0;}
    if(archive){ free_media_bytes(archive);archive=nullptr;}
    Object *templates=originals;
    if(templates) {
        CreationLock lock(allocation_guard);
        delete[] templates;
    }
    originals=nullptr;
}

inline void Bank::operator delete(void* p) noexcept { return_storage(p); }
Bank *Manager::support_4cf0a0(int,int) {
    Manager *manager=animation;
    Bank *bank=manager->open_bank(63,network_animation_key);
    if(bank) {
        bank->blocked=1;
        do { bank=manager->support_4ce490(bank); } while(bank->blocked);
    }
    return bank;
}

void Manager::support_4cdc10(int index) {
    if(index<0 || static_cast<unsigned>(index)>=64)return;
    Bank *&entry=resources[index];
    if(entry) {
        entry->clear();
        if(entry) {
            std::destroy_at(entry);
            CreationLock scope(allocation_guard);
            ::operator delete(entry);
        }
        entry=nullptr;
    }
}
