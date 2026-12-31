struct ScreenRipple {
 unsigned char toGrid[0x619c];StageGrid* mesh;float phase;int blue,green,red,alpha;
 __declspec(dllexport) void update_ripple();
};
static unsigned char radialChannel(int source,float wave){
 const float c=float(source);
 const int result=int(c-c*wave/2.f);
 return static_cast<unsigned char>(result<0?0:result>255?255:result);
}
void ScreenRipple::update_ripple(){
 CreationLock lock(creation_guard);
 if(!mesh)return;
 auto *vertex=static_cast<GridVertex*>(mesh->vertices);
 mesh->set_position_bounds(0.f,0.f,float(frontend.settings.minWidth),float(frontend.settings.minHeight));
 float cx=float(frontend.settings.minWidth)/2.f+float(graphics.regions.x),cy=float(frontend.settings.minHeight)/2.f+float(graphics.regions.y);
 vertex+=mesh->columns;
 for(int r=0;r<mesh->rows-2;++r){
  ++vertex;
  for(int c=0;c<mesh->columns-2;++c,++vertex){
   const float dx=vertex->position.x-cx,dy=vertex->position.y-cy;
   const float distance=float(runtime_sqrt(double(dx*dx+dy*dy)));
   const float angle=wrap(wrap((pi*2.f)*distance/120.f)+phase);
   const float s=stageSin(angle),co=stageCos(angle),value=co+s;
   vertex->position.x+=s*14.f;vertex->position.y+=co*14.f;vertex->position.z+=0.f;
   auto *color=reinterpret_cast<unsigned char*>(&vertex->color);
   color[2]=radialChannel(red,value);color[1]=radialChannel(green,value);color[0]=radialChannel(blue,value);color[3]=static_cast<unsigned char>(alpha);
  }
  ++vertex;
 }
 phase=wrap(phase-pi/100.f);
}
