extern "C" {
extern const char null_resource[],version_mismatch[],resource_name_format[],texture_missing[];
extern int resource_log;
int __cdecl format_resource_path(char*,const char*,...);
void __cdecl report_resource_failure(int*,const char*,...);
extern unsigned char *(__cdecl *read_encoded_file)(const char*,unsigned *,int);
}
struct Store { static unsigned char *read(const char*path,unsigned*size,int from_archive); };
unsigned char *Store::read(const char*path,unsigned*size,int from_archive){return read_encoded_file(path,size,from_archive);}
int Manager::f_4ce770(Scripts* bank,int index,ResourceChunk* h) {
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
Surface::Surface(): texture(nullptr),encoded(nullptr),encoded_bytes(0),bytes_per_pixel(0),info(nullptr),flags(0) {}
Entry::Entry() : bank_id(0), image(0), texture(0), left(0), top(0), right(0), bottom(0), height(0), width(0), x(0), y(0), sx(0), sy(0), rotation(0), x0(0), y0(0), x1(0), y1(0), h(0), w(0), scale_u(0), scale_v(0) {}
extern "C" {
extern const char archive_name_format[];

extern void *(__cdecl *acquire_resource_array)(unsigned,unsigned,int);
extern Record *(__cdecl *create_templates)(unsigned);
}

void archive_key_parts(const char *,char *,char *);
int Scripts::open_archive(const char* name) {
    char path[260];format_resource_path(path,archive_name_format,name);
    auto* head=reinterpret_cast<ResourceChunk*>(Store::read(path,nullptr,0));
    if (!head) return -1;
    archive=head; archive_key_parts(name,key_name,key_stem);
    unsigned n=0,total_sprites=0,total_scripts=0;
    for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        ++n;total_sprites+=h->sprites;total_scripts+=h->scripts;
        if(!h->next_offset) break;
    }
    texture_count=n;
    targets=static_cast<Surface*>(acquire_resource_array(n,sizeof(Surface),1));
    for(unsigned i=0;i<n;++i) new (&targets[i]) Surface();
    entries=static_cast<Entry*>(acquire_resource_array(total_sprites,sizeof(Entry),1));
    for(unsigned i=0;i<total_sprites;++i) new (&entries[i]) Entry();
    programs=static_cast<u8**>(acquire_resource_array(total_scripts,sizeof(u8*),1));
    template_count=total_scripts;sprite_count=total_sprites;
    int k=0; for(auto *h=head;;h=reinterpret_cast<ResourceChunk*>(reinterpret_cast<u8*>(h)+h->next_offset)) {
        Manager handler;
        if(handler.f_4ce770(this,k,h)<0)return 0;
        if(!h->next_offset) break;
        ++k;
    }
    originals=create_templates(total_scripts);return 0;
}

