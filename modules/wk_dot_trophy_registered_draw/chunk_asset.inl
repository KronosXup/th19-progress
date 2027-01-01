inline Entry::Entry() : bank_id(0), image(0), texture(0), left(0), top(0), right(0), bottom(0), height(0), width(0), x(0), y(0), sx(0), sy(0), rotation(0), x0(0), y0(0), x1(0), y1(0), h(0), w(0), scale_u(0), scale_v(0) {}
// AMN version-8: texture record, sprite-offset table, then (id, byte offset) scripts.
struct SourceSprite {
    unsigned id;
    float left, top, width, height;
    float x, y, sx, sy, rotation;
};
struct SourceScript {int number;unsigned offset;};
struct TextureChunk {unsigned signature,format;short width,height;unsigned bytes;};
struct Rect {int x,y,r,b;};
struct ImageInfo {unsigned words[7];};
extern "C" {
extern void (__cdecl *resource_note)(int reason,const char* name);
}
int Manager::load_chunk(Bank* bank,int index,int first_sprite,int first_script,ResourceChunk* h) {
    if (!h || h->version!=8) {resource_note(h?2:1,nullptr);return -1;}
    Surface &s=bank->targets[index];s.info=h;
    auto *data=reinterpret_cast<u8*>(h);
    if(!h->has_image) {
        const char *name=reinterpret_cast<const char*>(data+h->name_offset);
        if(*name=='@'){
            if(name[1]=='R'){
                h->width=static_cast<unsigned short>(viewport_size.width);
                h->height=static_cast<unsigned short>(viewport_size.height);
                create_render_target(&s,viewport_size.width,viewport_size.height);
            }else{
                bank->material_bytes+=create_texture_surface(&s,h->width,h->height,h->format);
            }
        }else{
            int w=h->width, ht=h->height,fmt=h->format;
            Rect src={h->x,h->y,h->x+(w<h->clip_w?w:h->clip_w),h->y+(ht<h->clip_h?ht:h->clip_h)};
            s.flags&=~1u;
            if(s.info->scale_content && magnification<2.f){w=int(w*magnification*.5f);ht=int(ht*magnification*.5f);}
            Rect dst={0,0,w,ht};
            d3dx_create_texture(graphics.device,w,ht,1,0,animation_d3d_format[fmt],1,&s.texture);
            TextureLevel *level=nullptr;s.texture->GetSurfaceLevel(0,&level);
            unsigned filter=s.info->scale_content && magnification<2.f?0x30004:1;
            long err=d3dx_load_surface_memory(level,nullptr,&dst,reinterpret_cast<const void*>(s.unknown),s.encoded_bytes,&src,filter,0,nullptr);
            if(level)level->Release();
            if(err){resource_note(3,name);return -1;}
            repair_transparent_neighbors(s.texture);
            int bytes=int(unsigned(w)*unsigned(ht)*animation_format_size[fmt]);
            s.bytes_per_pixel=animation_format_size[fmt];
            if(bytes<0){resource_note(3,name);return -1;}bank->material_bytes+=bytes;
        }
    }else{
        TextureChunk *image=reinterpret_cast<TextureChunk*>(data+h->texture_offset);
        int w=h->width,ht=h->height,fmt=h->format;
        s.flags&=~1u;
        Rect dst={0,0,image->width,image->height};
        if(s.info->scale_content && magnification<2.f){
            dst.r=int(dst.r*magnification*.5f);dst.b=int(dst.b*magnification*.5f);
            w=int(w*magnification*.5f);ht=int(ht*magnification*.5f);
        }
        if(d3dx_create_texture(graphics.device,w,ht,1,0,animation_d3d_format[fmt],1,&s.texture)) {resource_note(4,nullptr);return -1;}
        TextureLevel *lv=nullptr;s.texture->GetSurfaceLevel(0,&lv);ImageInfo result;
        unsigned filter=s.info->scale_content && magnification<2.f?0x30004:1;
        d3dx_load_surface_memory(lv,nullptr,&dst,image+1,image->bytes,nullptr,filter,0,&result);
        s.bytes_per_pixel=animation_format_size[fmt];if(lv)lv->Release();
        int bytes=int(unsigned(w)*unsigned(ht)*animation_format_size[fmt]);if(bytes<0){resource_note(4,nullptr);return -1;}
        bank->material_bytes+=bytes;
    }
    SurfaceDesc desc;s.texture->GetLevelDesc(0,&desc);
    const unsigned *offsets=reinterpret_cast<const unsigned*>(h+1);
    Entry material;
    for(unsigned i=0;i<h->sprite_count;++i) {
        auto &spr=*reinterpret_cast<const SourceSprite*>(data+*offsets++);
        material.bank_id=bank->number;material.image=index;material.texture=(unsigned(bank->number)<<8)|unsigned(index);
        float sx=float(desc.width)/h->width, sy=float(desc.height)/h->height;
        material.left=spr.left*sx;material.top=spr.top*sy;
        material.right=(spr.left+spr.width)*sx;material.bottom=(spr.top+spr.height)*sy;
        material.width=float(desc.width);material.height=float(desc.height);
        material.x=spr.x;material.y=spr.y;material.sx=spr.sx;material.sy=spr.sy;material.rotation=spr.rotation;
        material.scale_u=sx;material.scale_v=sy;
        const int j=first_sprite+i;bank->entries[j]=material;
        bank->entries[j].x0=bank->entries[j].left/bank->entries[j].width;bank->entries[j].x1=bank->entries[j].right/bank->entries[j].width;bank->entries[j].y0=bank->entries[j].top/bank->entries[j].height;bank->entries[j].y1=bank->entries[j].bottom/bank->entries[j].height;
        bank->entries[j].w=(bank->entries[j].right-bank->entries[j].left)/sx;bank->entries[j].h=(bank->entries[j].bottom-bank->entries[j].top)/sy;
    }
    auto *scripts=reinterpret_cast<const SourceScript*>(offsets);
    for(unsigned i=0;i<h->script_count;++i)bank->scripts[first_script+i]=data+scripts[i].offset;
    return 1;
}
