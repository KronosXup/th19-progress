using u8=unsigned char;using u16=unsigned short;using u32=unsigned;
extern "C" {extern int bitmap_format,bitmap_pitch;extern unsigned bitmap_width,bitmap_height;extern u8* bitmap_data;}
struct Surface1555 {u16 color:15, alpha:1;};
struct Surface4444 {u16 b:4,g:4,r:4,a:4;};
struct Bgra {u8 b,g,r,a;};
__declspec(dllexport) bool __stdcall invert_glyph_alpha(int rows,int) {
 auto* data=bitmap_data;int bytes=bitmap_pitch*rows;
 switch(bitmap_format){
 case 21:for(int i=3;i<bytes;i+=4)data[i]^=255;break;
 case 25:{auto* p=reinterpret_cast<Surface1555*>(data);for(int i=0;i<bytes;i+=2,++p){auto& c=*p;c.alpha^=1;if(c.alpha==0)c.color=0;}}break;
 case 26:for(int i=1;i<bytes;i+=2){data[i]^=0xf0;if((data[i]&0xf0)!=0 && (data[i]&0xf0)!=0xf0)data[i]|=0xf0;}break;
 default:return false;
 }return true;
}
void f_4b3cc0(unsigned rgb[3],const Surface4444 &s,unsigned &count){
    const u16 bits=__builtin_bit_cast(u16,s);
    if (bits >= 0x1000) { rgb[0]+=(bits>>8)&15;rgb[1]+=(bits>>4)&15;rgb[2]+=bits&15;++count; }
}
void f_4b3d00(unsigned rgb[3],const Bgra &s,unsigned &count){
    if(s.a){rgb[0]+=s.r;rgb[1]+=s.g;rgb[2]+=s.b;++count;}
}
#include "formats.h"
BitmapFormat *BitmapCache::f_4b3d30(int code){
    int i=0;
    while(glyph_formats[i].code!=-1 && glyph_formats[i].code!=code) ++i;
    return code==-1 ? nullptr : &glyph_formats[i];
}
struct Samples {unsigned rgb[3], n;void take(const Bgra &s){f_4b3d00(rgb,s,n);}void take(const Surface4444 &s){f_4b3cc0(rgb,s,n);}void mean(){if(n>1){for(int i=0;i<3;++i)rgb[i]/=n;}}};
__declspec(dllexport) bool __stdcall blend_glyph_neighbors(unsigned rows) {
 if(bitmap_format==21){auto* p=reinterpret_cast<Bgra*>(bitmap_data); for(unsigned y=0;y<rows;++y)for(unsigned x=0;x<bitmap_width;++x,++p){
  if(p->a)continue;
  Samples s={};if(x)s.take(p[-1]);if(x<bitmap_width-1)s.take(p[1]);
  if(y)s.take(p[-(bitmap_pitch/static_cast<int>(sizeof(Bgra)))]);if(y<bitmap_height-1)s.take(p[bitmap_pitch/static_cast<int>(sizeof(Bgra))]);
  s.mean();p->r=s.rgb[0]>>0;p->g=s.rgb[1]>>0;p->b=s.rgb[2]>>0;
 }
}
 else if(bitmap_format==26){auto* p=reinterpret_cast<Surface4444*>(bitmap_data); for(unsigned y=0;y<rows;++y)for(unsigned x=0;x<bitmap_width;++x,++p){
  if(p->a)continue;
  Samples s={};if(x)s.take(p[-1]);if(x<bitmap_width-1)s.take(p[1]);
  if(y)s.take(p[-(bitmap_pitch/static_cast<int>(sizeof(Surface4444)))]);if(y<bitmap_height-1)s.take(p[bitmap_pitch/static_cast<int>(sizeof(Surface4444))]);
  s.mean();p->r=s.rgb[0]>>1;p->g=s.rgb[1]>>1;p->b=s.rgb[2]>>1;
 }
}
 return true;
}

#include "mask.h"
unsigned alpha(u16 pixel){return pixel>>12;}
__declspec(dllexport) bool __stdcall smooth_glyph_alpha(int rows){
 if(bitmap_format==26){
  auto *dst=(u16*)bitmap_data;int w=int(bitmap_width);
  auto *saved=(u16*)reserve_bitmap(2*w*rows+1,2);
  copy_bitmap(saved,dst,2*int(bitmap_width)*rows);
  w=int(bitmap_width);const u16 *p=saved+w;u16 *out=dst+w;
  for(int i=0;i<(rows-2)*int(bitmap_width);++i,++p,++out){
   if(!alpha(*p)&&i%int(bitmap_width)){
    unsigned straight=alpha(p[w])+alpha(p[-w])+alpha(p[-1])+alpha(p[1]);
    unsigned diagonal=alpha(p[w-1])+alpha(p[w+1])+alpha(p[-1-w])+alpha(p[1-w]);
    *out=u16((*out&0xfff)|((2*straight+diagonal)/14<<12));
   }
  }
  release_bitmap(saved);
 }
 return true;
}

struct FontDescription {int height,width,escapement,orientation,weight; unsigned char italic,underline,strikeout,charset,out_precision,clip_precision,quality,pitch; wchar_t face[32];};
struct NamedFont { FontDescription logical; wchar_t full_name[64],style[32],script[32];};
static_assert(sizeof(FontDescription)==92);
extern "C" {extern const wchar_t preferred_face_name[5];extern int preferred_face_found;}
extern "C" int __cdecl wcscmp(const wchar_t*,const wchar_t*);
__declspec(dllexport) int __stdcall f_4b3630(const NamedFont* font,const void*,unsigned,int) {
 if(wcscmp(font->full_name,preferred_face_name)==0){preferred_face_found=1;return 0;} return 1;
}
