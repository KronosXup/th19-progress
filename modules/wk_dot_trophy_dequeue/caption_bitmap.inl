#include "caption_bitmap.h"
void* reserve_caption_bitmap(unsigned bytes) {
    std::lock_guard<Lock> hold(allocation_guard);
    return ::operator new(bytes);
}
void release_caption_bitmap(void* memory) {
    if(memory) {
        std::lock_guard<Lock> hold(allocation_guard);
        ::operator delete(memory);
    }
}
using u8=unsigned char;using u16=unsigned short;using u32=unsigned;
extern "C" {extern int bitmap_format,bitmap_pitch;extern unsigned bitmap_width,bitmap_height;extern u8* bitmap_data;}
struct Surface1555 {u16 color:15, alpha:1;};
struct Surface4444 {u16 b:4,g:4,r:4,a:4;};
struct Bgra {u8 b,g,r,a;};

__declspec(dllexport) bool __stdcall support_4b3690(int rows,int) {
 auto* data=(u8*)glyph_surface.bits;int bytes=glyph_surface.stride*rows;
 switch(glyph_surface.code){
 case 21:for(int i=3;i<bytes;i+=4)data[i]^=255;break;
 case 25:{auto* p=reinterpret_cast<Surface1555*>(data);for(int i=0;i<bytes;i+=2,++p){auto& c=*p;c.alpha^=1;if(c.alpha==0)c.color=0;}}break;
 case 26:for(int i=1;i<bytes;i+=2){data[i]^=0xf0;if((data[i]&0xf0)!=0 && (data[i]&0xf0)!=0xf0)data[i]|=0xf0;}break;
 default:return false;
 }return true;
}
struct ColorSamples {unsigned red,green,blue,count;
   void take(const Bgra& c){if(c.a){red+=c.r;green+=c.g;blue+=c.b;++count;}}
   void take(const Surface4444& c){u16 bits=__builtin_bit_cast(u16,c);if(bits>=0x1000){red+=(bits>>8)&15;green+=(bits>>4)&15;blue+=bits&15;++count;}}
   void mean(){if(count>1){red/=count;green/=count;blue/=count;}}
  };
  __declspec(dllexport) bool __stdcall support_4b3930(unsigned rows) {
switch(glyph_surface.code){ case 21: {auto* p=reinterpret_cast<Bgra*>(glyph_surface.bits); for(unsigned y=0;y<rows;++y)for(unsigned x=0;x<glyph_surface.width;++x,++p){
  if(p->a)continue;
  ColorSamples s{};if(x)s.take(p[-1]);if(x<glyph_surface.width-1)s.take(p[1]);
  if(y)s.take(p[-(glyph_surface.stride/static_cast<int>(sizeof(Bgra)))]);if(y<glyph_surface.height-1)s.take(p[glyph_surface.stride/static_cast<int>(sizeof(Bgra))]);
  s.mean();p->r=s.red>>0;p->g=s.green>>0;p->b=s.blue>>0;
 }
}
break; case 26: {auto* p=reinterpret_cast<Surface4444*>(glyph_surface.bits); for(unsigned y=0;y<rows;++y)for(unsigned x=0;x<glyph_surface.width;++x,++p){
  if(p->a)continue;
  ColorSamples s{};if(x)s.take(p[-1]);if(x<glyph_surface.width-1)s.take(p[1]);
  if(y)s.take(p[-(glyph_surface.stride/static_cast<int>(sizeof(Surface4444)))]);if(y<glyph_surface.height-1)s.take(p[glyph_surface.stride/static_cast<int>(sizeof(Surface4444))]);
  s.mean();p->r=s.red>>1;p->g=s.green>>1;p->b=s.blue>>1;
 }
}
break;}
 return true;
}


unsigned alpha(u16 pixel){return pixel>>12;}
__declspec(dllexport) bool __stdcall support_4b3760(int rows){
 if(glyph_surface.code==26){
  auto *dst=(u16*)glyph_surface.bits;int w=int(glyph_surface.width);
  auto *saved=(u16*)reserve_caption_bitmap(2*w*rows+1);
  std::memcpy(saved,dst,2*int(glyph_surface.width)*rows);
  w=int(glyph_surface.width);const u16 *p=saved+w;u16 *out=dst+w;
  for(int i=0;i<(rows-2)*int(glyph_surface.width);++i,++p,++out){
   if(!alpha(*p)&&i%int(glyph_surface.width)){
    unsigned straight=alpha(p[w])+alpha(p[-w])+alpha(p[-1])+alpha(p[1]);
    unsigned diagonal=alpha(p[w-1])+alpha(p[w+1])+alpha(p[-1-w])+alpha(p[1-w]);
    *out=u16((*out&0xfff)|((2*straight+diagonal)/14<<12));
   }
  }
  release_caption_bitmap(saved);
 }
 return true;
}


#include <wchar.h>
extern "C"
void raster_animation_caption(int* rectangle,int x,int pixels,unsigned fill,unsigned border,const char* text,Texture* texture,int face,int spacing,int shadow){
 FontHandle font;
 switch(face){case 0:font=primary_font;break;
 case 1:font=family1;break;case 2:font=family2;break;
 case 3:font=family3;break;case 4:font=family4;break;case 5:font=family5;break;
 case 6:font=family6;break;case 7:font=family7;break;
 case 8:font=large_font;break;case 10:font=family10;break;case 11:font=family11;break;
 case 12:font=family12;break;case 13:font=family13;break;default:font=default_font;break;}
 std::memset(glyph_surface.bits,0,glyph_surface.size);
 wchar_t wide[257]; std::memset(wide,0,sizeof wide);
 convert_text(932,0,text,-1,wide,256);
 FontHandle dc=glyph_surface.dc;
 auto old=select_object(dc,font);
 int point=pixels<17?17:pixels;
 int rows=point*2+16;
 support_4b3690(rows,point);
 set_background_mode(dc,1);
 int length=int(wcslen(wide));
 if(spacing==0){
  int center=x+2;
  if(shadow){
   set_text_color(dc,border);
   text_out(dc,x+3,1,wide,length);text_out(dc,x+1,1,wide,length);
   text_out(dc,x+3,3,wide,length);text_out(dc,x+1,3,wide,length);
   text_out(dc,x+4,2,wide,length);text_out(dc,x,2,wide,length);
   text_out(dc,center,0,wide,length);text_out(dc,center,4,wide,length);
  }
  set_text_color(dc,fill);text_out(dc,center,2,wide,length);
 }else{
  int at=x-2;
  for(int i=0;i<length;++i){
   wchar_t letter[2]{wide[i],L'\0'};
   if(shadow){
    set_text_color(dc,border);
    text_out(dc,at+4,4,letter,1);text_out(dc,at,4,letter,1);
    text_out(dc,at+4,0,letter,1);text_out(dc,at,0,letter,1);
   }
   set_text_color(dc,fill);text_out(dc,at+2,2,letter,1);
   at+=spacing;
  }
 }
 select_object(dc,old);
 support_4b3690(rows,point);support_4b3760(rows);support_4b3930(unsigned(rows));
 select_object(dc,old);
 auto *dest=reinterpret_cast<FontRect*>(rectangle);
 FontRect used{0,0,dest->right-dest->left,dest->bottom-dest->top};
 if(used.right>1024)used.right=1024;
 if(font_baseline&&face!=6&&face!=2){used.top=6;used.bottom+=6;}
 auto *tex=reinterpret_cast<FontTexture*>(texture);
 FontResource surface;
 tex->vt->getSurface(tex,0,&surface);
 upload_font(surface,nullptr,dest,glyph_surface.bits,glyph_surface.code,glyph_surface.stride,nullptr,&used,1,0);
 if(surface){auto *p=static_cast<FontSurface*>(surface);p->vt->release(p);}
}
