Surface::Surface(): texture(nullptr),encoded(nullptr),encoded_bytes(0),bytes_per_pixel(0),info(nullptr),flags(0) {}
extern "C" {
extern const char null_resource[],version_mismatch[],resource_name_format[],texture_missing[];
extern int resource_log;
int __cdecl format_resource_path(char*,const char*,...);
void __cdecl report_resource_failure(int*,const char*,...);
extern unsigned char *(__cdecl *read_encoded_file)(const char*,unsigned *,int);
}
struct Store { static unsigned char *read(const char*path,unsigned*size,int from_archive); };
unsigned char *Store::read(const char*path,unsigned*size,int from_archive){return read_encoded_file(path,size,from_archive);}
int Manager::preload_texture(Bank* bank,int index,ResourceChunk* h) {
    if(!h){ report_resource_failure(&resource_log,null_resource); return -1; }
    if(h->version!=8){ report_resource_failure(&resource_log,version_mismatch); return -1; }
    if(!h->has_image){
        const char* name=reinterpret_cast<const char*>(h)+h->name_offset;
        if(*name!='@'){
            char path[260]; unsigned n; unsigned char *file;
            format_resource_path(path,resource_name_format,name);
            file=Store::read(path,&n,1);
            if(!file){ report_resource_failure(&resource_log,texture_missing,name); return -1; }
            bank->targets[index].encoded_bytes=n;
            bank->targets[index].encoded=file;
        }
    }
    return 1;
}

extern "C" {
extern const char archive_name_format[];

extern void *(__cdecl *acquire_resource_array)(unsigned,unsigned,int);
extern Object *(__cdecl *create_templates)(unsigned);
}

void archive_key_parts(const char *,char *,char *);
int Bank::open_archive(const char* name) {
    char path[260];format_resource_path(path,archive_name_format,name);
    auto* head=reinterpret_cast<ResourceChunk*>(Store::read(path,nullptr,0));
    if (!head) return -1;
    archive=head; archive_key_parts(name,key_name,key_stem);
    unsigned n=0,total_sprites=0,total_scripts=0;
    for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        ++n;total_sprites+=h->sprite_count;total_scripts+=h->script_count;
        if(!h->next_offset) break;
    }
    texture_count=n;
    targets=static_cast<Surface*>(acquire_resource_array(n,sizeof(Surface),1));
    for(unsigned i=0;i<n;++i) new (&targets[i]) Surface();
    entries=static_cast<Entry*>(acquire_resource_array(total_sprites,sizeof(Entry),1));
    for(unsigned i=0;i<total_sprites;++i) new (&entries[i]) Entry();
    scripts=static_cast<u8**>(acquire_resource_array(total_scripts,sizeof(u8*),1));
    template_count=total_scripts;reserved=total_sprites;
    int k=0; for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        if(!h||h->version!=8) {report_resource_failure(&resource_log,h?version_mismatch:null_resource);return 0;}
        if (!h->has_image) {
            const char* file=reinterpret_cast<const char*>(h)+h->name_offset;
            if(*file!='@') {
                char asset[260]; unsigned bytes;format_resource_path(asset,resource_name_format,file);
                auto *payload=Store::read(asset,&bytes,1);
                if(!payload){report_resource_failure(&resource_log,texture_missing,file);return 0;}
                targets[k].encoded_bytes=bytes;targets[k].encoded=payload;
            }
        }
        if(!h->next_offset) break;
        ++k;
    }
    originals=create_templates(total_scripts);return 0;
}

extern "C" {
extern const char network_animation_key[];
extern Bank *(__cdecl *allocate_bank_record)(unsigned);
extern void (__cdecl *release_bank_record)(Bank*);
extern void (__cdecl *trace_bank_open)(const char*);
extern void (__cdecl *report_bank_full)();
}
Bank *Manager::open_bank(int slot,const char *name) {
    trace_bank_open(name);
    if(slot>=64) { report_bank_full();return nullptr; }
    if(slot<0) return nullptr; // supported loader API accepts nonnegative slots
    Bank *bank=allocate_bank_record(sizeof(Bank));
    bank->number=0;clear_bytes(bank->key_name,0,sizeof(bank->key_name));clear_bytes(bank->key_stem,0,sizeof(bank->key_stem));
    bank->archive=nullptr;bank->originals=nullptr;bank->texture_count=0;bank->template_count=0;bank->reserved=0;
    bank->entries=nullptr;bank->scripts=nullptr;bank->targets=nullptr;bank->blocked=0;bank->unknown230=0;bank->material_bytes=0;bank->issued=0;bank->tail23c=0;
    resources[slot]=bank;bank->number=slot;
    if(bank->open_archive(name)!=0) {release_bank_record(bank);return nullptr;}
    return bank;
}
Bank *Manager::open_synchronous_bank(int,int) {
    Manager *manager=animation;
    Bank *bank=manager->open_bank(63,network_animation_key);
    if(bank) {
        bank->blocked=1;
        do { bank=manager->pump_resources(bank); } while(bank->blocked);
    }
    return bank;
}
