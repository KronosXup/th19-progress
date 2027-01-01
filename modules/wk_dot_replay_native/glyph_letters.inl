static inline bool proportional(unsigned face){return (face>=6&&face<=9)||face==12||face==13;}
static inline bool tallDigits(unsigned face){return face==4||face==5||face==10||face==11;}
static inline int symbolIndex(unsigned c,int base,bool extended){return c<32?(extended?0x3ad:0x349)-int(c):base+int(c);}
static inline const Entry& glyph(const Object&s,Manager *atlas){return atlas->resources[s.other_file]->entries[s.index];}
static inline void setGlyph(Object&s,Manager *atlas,int n){
 const Entry &e=atlas->resources[s.other_file]->entries[n];s.index=n;
 s.x0_copy=s.x0=e.x0;s.x1_copy=s.x1=e.x1;s.y0_copy=s.y0=e.y0;s.y1_copy=s.y1=e.y1;
}
static inline void paintDrawItem(Object&s,float angle){
 Manager*renderer=animation;
 if(angle==0.f)renderer->f_4c8d30(&s,&quad_vertices[0],&quad_vertices[1],&quad_vertices[2],&quad_vertices[3]);
 else renderer->f_4c8780(&s,&quad_vertices[0],&quad_vertices[1],&quad_vertices[2],&quad_vertices[3]);
 renderer->submit(&s,angle==0.f);
}

void AsciiInf::drawGlyph(AsciiMessage *msg){
 Object &s=first_sprite;const auto *str=reinterpret_cast<const unsigned char*>(msg->text);int length=static_cast<int>(std::strlen(msg->text));
 s.active=1;s.scale=0;s.g[1]=s.g[2]=1;s.pos=msg->position;s.stretch={msg->first,msg->second};s.size_dirty=1;
 float cell=0,row=0;
 switch(msg->type){
 case 1:s.style_flags=0;cell=6.f*msg->first;row=9.f*msg->second;break;
 case 6:case 8:s.style_flags=msg->first!=1.f;cell=24.f;row=32.f;cell/=2.f;row/=2.f;row*=msg->second;cell*=msg->first;break;
 case 7:case 9:s.style_flags=msg->first!=1.f;cell=35.f;row=47.f;cell/=2.f;row/=2.f;row*=msg->second;cell*=msg->first;break;
 case 2:s.style_flags=0;cell=7.f*msg->first;row=10.f*msg->second;break;
 case 3:s.style_flags=1;cell=7.f*msg->first;row=10.f*msg->second;break;
 case 4:case 10:case 11:s.style_flags=0;cell=12.f*msg->first;row=16.f*msg->second;break;
 case 5:s.style_flags=1;cell=12.f*msg->first;row=16.f*msg->second;break;
 case 12:case 13:s.style_flags=msg->first!=1.f;cell=14.f;row=23.f;cell/=2.f;row/=2.f;row*=msg->second;cell*=msg->first;break;
 case 0:default:s.style_flags=msg->first!=1.f;cell=float(int(field))*msg->first;row=14.f*msg->second;break;}
 Manager *atlas=animation;float left=0,top=0;unsigned face=msg->type;switch(msg->p1){case 2:{ float x=0,advance=0;
 switch(face){
 case 6:case 7:case 8:case 9:{
  int base=(face==6||face==8)?288:484;
  for(const auto*p=str;*p;++p){setGlyph(s,atlas,int(*p)+base);x+=atlas->resources[s.other_file]->entries[int(*p)+base].w/(3.f-magnification);}
  left=-x*msg->first;break;}
 case 12:case 13:
  for(const auto*p=str;*p;++p){setGlyph(s,atlas,symbolIndex(*p,680,false));x+=glyph(s,atlas).w/(3.f-magnification);}
  left=-x*msg->first;break;
 case 2:case 3:
  for(const auto*p=str;*p;++p){advance=*p=='.'?4.f*msg->first:cell;x-=advance*magnification;}left=x;break;
 case 4:case 5:case 10:case 11:
  for(const auto*p=str;*p;++p){advance=*p==','?4.f*msg->first:cell;x-=advance*magnification;}left=x;break;
 default:x=-float(length)*cell;left=x*magnification;break;
 }break;}
 case 0:{ float x=0,advance=0;
 switch(face){
 case 6:case 7:case 8:case 9:{
  int base=(face==6||face==8)?288:484;
  for(const auto*p=str;*p;++p){setGlyph(s,atlas,int(*p)+base);x+=atlas->resources[s.other_file]->entries[int(*p)+base].w/(3.f-magnification);}
  left=(-x*msg->first)/2.f;break;}
 case 12:case 13:
  for(const auto*p=str;*p;++p){setGlyph(s,atlas,symbolIndex(*p,680,false));x+=glyph(s,atlas).w/(3.f-magnification);}
  left=(-x*msg->first)/2.f;break;
 case 2:case 3:
  for(const auto*p=str;*p;++p){advance=*p=='.'?4.f*msg->first:cell;advance/=2.f;x-=advance*magnification;}left=x;break;
 case 4:case 5:case 10:case 11:
  for(const auto*p=str;*p;++p){advance=*p==','?4.f*msg->first:cell;advance/=2.f;x-=advance*magnification;}left=x;break;
 default:x=-float(length)*cell;x/=2.f;left=x*magnification;break;
 }break;}
 default:break;}
 if(msg->p2==0)top=(-row/2.f)*magnification;else if(msg->p2==2)top=-row*magnification;
 float x=left,y=top;
 for(auto*p=str;*p;++p){
  unsigned c=*p;face=msg->type;
  if(c=='\n'){x=left;y+=row*msg->second*magnification;continue;}
  if(c==' '&&!(face>=6&&face<=9)){x+=cell*magnification;continue;}
  float yShift=0.f; int simpleIndex;
  switch(face){
 case 0:simpleIndex=int(c)-32;goto simple_glyph;
 case 1:simpleIndex=int(c)+66;goto simple_glyph;
 case 6:simpleIndex=int(c)+288;goto simple_glyph;case 7:simpleIndex=int(c)+484;goto simple_glyph;
 case 8:simpleIndex=int(c)+386;goto simple_glyph;case 9:simpleIndex=int(c)+582;
 simple_glyph:setGlyph(s,atlas,simpleIndex);break;
 case 12:setGlyph(s,atlas,symbolIndex(c,680,false));break;case 13:setGlyph(s,atlas,symbolIndex(c,780,true));break;
 case 2:case 3:
  cell=7.f*msg->first;
  if (c>='a'&&c<='z')setGlyph(s,atlas,int(c)+116);
  else if (c>='A'&&c<='Z')setGlyph(s,atlas,int(c)+148);
  else if(c=='/')setGlyph(s,atlas,206);
  else if(c==':')setGlyph(s,atlas,207);
  else if(c=='-')setGlyph(s,atlas,208);
  else if(c=='*')setGlyph(s,atlas,209);
  else if(c=='%')setGlyph(s,atlas,210);
  else if(c=='$')setGlyph(s,atlas,287);
  else if(c=='.'){setGlyph(s,atlas,211);cell=4.f*msg->first;}
  else if(c=='+')setGlyph(s,atlas,212);
  else setGlyph(s,atlas,int(c)+148);
  break;
 case 4:case 5:case 10:case 11:{
  int base=face==10?269:face==11?254:239;cell=12.f*msg->first;
  if(c=='/')setGlyph(s,atlas,base+10);
  else if(c=='.')setGlyph(s,atlas,base+11);
  else if(c=='s')setGlyph(s,atlas,base+12);
  else if(c=='*')setGlyph(s,atlas,base+13);
  else if(c==','){setGlyph(s,atlas,base+14);cell=4.f*msg->first;yShift=magnification*3.f;}
  else setGlyph(s,atlas,base-48+int(c));
  break;}
 }
  const Entry &e=glyph(s,atlas);
  if(proportional(face)){cell=((e.w/(3.f-magnification))/magnification)*msg->first;s.width=(e.w/2.f)*magnification;s.height=(e.h/2.f)*magnification;}
  else {s.width=e.w;s.height=e.h;}
  s.size_dirty=1;float u=x+0.f,v=y+yShift;
  float sn=wave_sin(msg->mask),cs=wave_cos(msg->mask);
  float px=(u*cs-v*sn)+msg->position.x,py=(u*sn+v*cs)+msg->position.y;
  s.angle.z=msg->mask;s.rotate_dirty=1;
  if(msg->style){s.primary_color=(msg->color&0xff000000u);s.alpha_value=static_cast<unsigned char>(msg->color>>25);
   s.pos.x=magnification*2.f+px;s.pos.y=magnification*2.f+py;s.style_flags=s.stretch.x==1.f;paintDrawItem(s,msg->mask);}
  s.pos.x=px;s.pos.y=py;s.primary_color=msg->color;paintDrawItem(s,msg->mask);x+=cell*magnification;atlas=animation;
 }
}
