// Two-pass CPU text submission; the warning uses fixed labels or one signed decimal.
// The full game also supports other format specifiers, outside this caller.
void SecondaryResources::push_text(const Vec &p,const char *msg){
 if(count>=320)return;auto &row=text_rows[count++];unsigned i=0;
 for(;i<255 && msg[i];++i)row.text[i]=msg[i];row.text[i]=0;
 row.pos={p.x*magnification,p.y*magnification,p.z*magnification};
 row.layer=layer;row.tint=tint;row.sx=sx;row.sy=sy;row.reserved=prior;row.font=font;row.attr=attr;row.extra=extra;
 row.align_x=align_x;row.align_y=align_y;row.mode=mode;
}
void SecondaryResources::announce(const Vec &p,const char *fmt,int level) {
 char text[256];char *dst=text,*stop=text+255;
 while(*fmt && dst!=stop){
  if(fmt[0]=='%'&&fmt[1]=='d'){unsigned u=level<0?0u-unsigned(level):unsigned(level);if(level<0 && dst!=stop)*dst++='-';
   unsigned power=1000000000u;while(power>1 && u<power)power/=10;
   do {if(dst==stop)break;*dst++=char('0'+u/power);u%=power;power/=10;}while(power);fmt+=2;
  }else{*dst++=*fmt++;}
 }*dst=0;
 int shadow=font==6?8:font==7?9:font==10?11:font==12?13:0;
 if(shadow){auto old_font=font;auto old_tint=tint;font=shadow;tint=edge;push_text(p,text);font=old_font;tint=old_tint;}push_text(p,text);
}
