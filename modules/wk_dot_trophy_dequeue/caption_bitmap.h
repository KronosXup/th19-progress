#pragma once
using FontHandle=void*;
struct BitmapCache {
 unsigned char glyph_name[256];int code,width,height,size,stride;
 FontHandle dc,previous,bitmap;void* bits;
};
extern "C" {
 extern BitmapCache glyph_surface;
 extern FontHandle (__stdcall *select_object)(FontHandle,FontHandle);
}
struct FontRect {int left,top,right,bottom;};
using FontResource=void*;
struct FontTexture {
  struct API{void* base[18]; int(__stdcall *getSurface)(FontTexture*,unsigned,FontResource*);};
  API* vt;
};
struct FontSurface {
  struct API {void *query,*retain; unsigned(__stdcall *release)(FontSurface*);}; API* vt;
};
extern "C" {
 extern FontHandle primary_font, large_font, default_font, family1, family2, family3, family4, family5, family6, family7, family10, family11, family12, family13;
 extern unsigned font_baseline;
 extern int(__stdcall *convert_text)(unsigned,unsigned,const char*,int,wchar_t*,int);
 extern int(__stdcall *set_background_mode)(FontHandle,int);
 extern unsigned(__stdcall *set_text_color)(FontHandle,unsigned);
 extern int(__stdcall *text_out)(FontHandle,int,int,const wchar_t*,int);
 extern int(__stdcall *upload_font)(FontResource,void*,const FontRect*,const void*,unsigned,unsigned,const void*,const FontRect*,unsigned,unsigned);
}
