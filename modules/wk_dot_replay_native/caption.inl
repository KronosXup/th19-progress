// Caption glyph bounds and renderer state are shared by all text-bearing animation objects.
#include <cstdarg>
#include <cstring>
extern "C" int __cdecl resource_vformat(char*,unsigned,const char*,_locale_t,va_list);
extern "C" void raster_animation_caption(int*,int,int,unsigned,unsigned,const char*,Texture*,int,int,int);
extern "C" const float animation_face_sizes[14];
extern "C"
void __cdecl trophy_text(Manager* manager,Object* object,unsigned fill,unsigned border,int face,int stroke,const char* fmt,...) {
    float size=animation_face_sizes[face];
    char line[1280];
    va_list args;
    va_start(args,fmt);
    resource_vformat(line,sizeof line,fmt,nullptr,args);
    va_end(args);
    const Entry& glyph=animation->resources[object->other_file]->entries[object->index];
    int rect[4];
    const float* bounds=&glyph.left;
    for(int i=0;i<4;++i)rect[i]=int(bounds[i]);
    unsigned length=unsigned(strlen(line));
    float step=size*2.f-1.f;
    float halfWidth=glyph.w/2.f;
    int center=int(halfWidth-step*float(length)/4.f);
    unsigned slot=static_cast<unsigned>(glyph.texture>>8);
    if(slot>=64)reject_index();
    Texture* image=manager->resources[slot]->targets[static_cast<unsigned char>(glyph.texture)].texture;
    int pixels=int(size);
    int spacing=stroke*2;
    if(pixels<=0)pixels=17;
    else if(pixels<=8){object->active=1;return;}
    if(object->flags&0x40)raster_animation_caption(rect,center,pixels,fill,0,line,image,face,spacing,0);
    else raster_animation_caption(rect,center,pixels,fill,border,line,image,face,spacing,1);
    object->active=1;
}

void __cdecl Manager::drawCaptionRight(Object* object,unsigned fill,unsigned border,int face,int stroke,const char* fmt,...) {
    float size=animation_face_sizes[face];
    char line[1280];
    va_list args;
    va_start(args,fmt);
    resource_vformat(line,sizeof line,fmt,nullptr,args);
    va_end(args);
    const Entry& glyph=animation->resources[object->other_file]->entries[object->index];
    int rect[4];
    const float* bounds=&glyph.left;
    for(int i=0;i<4;++i)rect[i]=int(*bounds++);
    unsigned length=unsigned(strlen(line));
    float step=size*2.f-1.f;
    int center=int(glyph.w-step*float(length)/2.f);
    Texture* image=resources.at(glyph.texture>>8)->targets[glyph.texture&255].texture;
    int pixels=int(size);
    int spacing=stroke*2;
    if(pixels<=0)pixels=17;
    else if(pixels<=8)goto mark;
    if(!(object->flags&0x40))raster_animation_caption(rect,center,pixels,fill,border,line,image,face,spacing,1);
    else raster_animation_caption(rect,center,pixels,fill,0,line,image,face,spacing,0);
mark:
    object->active=1;
}
