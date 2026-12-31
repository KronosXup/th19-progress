struct GridVertex {Vec position;float w;unsigned color;float u,v;};
static_assert(sizeof(GridVertex)==28);
#include "stage_display.h"
__declspec(dllexport) void __stdcall set_viewport_origin(int x,int y){
    auto &v=graphics.regions;
    v.x=x;v.y=y; v.main=v.active; v.main.x=x;v.main.y=y;v.main.width=frontend.settings.minWidth;v.main.height=frontend.settings.minHeight;
    v.left.x=x-int(frontend.settings.scale*-16.f);v.left.y=y-int(frontend.settings.scale*-16.f);
    v.left.width=int(frontend.settings.scale*296.f);v.left.height=int(frontend.settings.scale*448.f);
    v.right.x=x-int(frontend.settings.scale*-328.f);v.right.y=y-int(frontend.settings.scale*-16.f);
    v.right.width=int(frontend.settings.scale*296.f);v.right.height=int(frontend.settings.scale*448.f);
}

void PlayfieldLayout::update_playfield_targets(int update){
 unsigned mode=(frontend.settings.options>>2)&31;
 if(mode==9||mode==8){
  int w=frontend.settings.monitorWidth,h=frontend.settings.monitorHeight;frontend.settings.windowWidth=w;frontend.settings.windowHeight=h;
  if(update){
    if(w>=2560 && h>=1920){stageResolutionClass=4;frontend.settings.scale=2.f;}
    else if(w>=1920 && h>=1440){stageResolutionClass=3;frontend.settings.scale=2.f;}
    else if(w>=1280 && h>=960){stageResolutionClass=2;frontend.settings.scale=2.f;}
    else if(w>=960 && h>=720){stageResolutionClass=1;frontend.settings.scale=1.5f;}
    else {stageResolutionClass=0;frontend.settings.scale=1.f;}
  }
  int width=int(640.f*frontend.settings.scale),height=int(480.f*frontend.settings.scale);
  if(mode==9){
    if(float(w)/float(h)>=float(width)/float(height)){frontend.settings.height=height;frontend.settings.width=int(float(height)*(float(w)/float(h)));}
    else{frontend.settings.width=width;frontend.settings.height=int(float(width)*(float(h)/float(w)));}
  } else if(float(w)/float(h)>=float(width)/float(height)){
    int step=height/2,k=height;while(k+step<h)k+=step;
    frontend.settings.height=int(float(height)*(float(h)/float(k)));frontend.settings.width=int(float(frontend.settings.height)*(float(w)/float(h)));
  } else {
    int step=width/2,k=width;while(k+step<w)k+=step;
    frontend.settings.width=int(float(height)*(float(w)/float(k)));frontend.settings.height=int(float(frontend.settings.height)*(float(h)/float(w)));
  }
 }else if(mode==7){frontend.settings.windowWidth=2560;frontend.settings.windowHeight=1920;frontend.settings.scale=2.f;}
 else if(mode==6){frontend.settings.windowWidth=1920;frontend.settings.windowHeight=1440;frontend.settings.scale=2.f;}
 else if(mode==2||mode==5){frontend.settings.windowWidth=1280;frontend.settings.windowHeight=960;frontend.settings.scale=2.f;}
 else if(mode==1||mode==4){frontend.settings.windowWidth=960;frontend.settings.windowHeight=720;frontend.settings.scale=1.5f;}
 else {frontend.settings.windowWidth=640;frontend.settings.windowHeight=480;frontend.settings.scale=1.f;}
 frontend.settings.minWidth=int(640.f*frontend.settings.scale);frontend.settings.minHeight=int(480.f*frontend.settings.scale);
 logicalWidth=640;logicalHeight=480;playWidth=296;playHeight=448;
 int x=horizontalMargin=(frontend.settings.minWidth-640)/2;int y=verticalMargin=(frontend.settings.minHeight-480)/2;
 sideLeft=x+16;sideRight=x+328;leftClip=leftClip2=x+16;
 scaledLeft=int(frontend.settings.scale*16.f);scaledRight=int(frontend.settings.scale*328.f);scaledInset=int(frontend.settings.scale*16.f);scaledInset2=int(frontend.settings.scale*16.f);
 sideCenter[0]=x+int(296.f/2.f+16.f);sideCenter[1]=x+int(296.f/2.f+328.f);sideTop[0]=sideTop[1]=y+16;
 middle1=frontend.settings.minWidth/2;centeredPlayY=(frontend.settings.minHeight-448)/2;middle2=frontend.settings.minWidth/2;scaledInset3=int(frontend.settings.scale*16.f);
}

void StageGrid::pack_strips() {
 if(!rows)return;
 const auto* source=static_cast<GridVertex*>(vertices);
 for(int i=0;i<rows-1;++i) {
  auto* dest=static_cast<GridVertex*>(static_cast<Object**>(indices)[i]->buffer);
  for(int j=0;j<columns;++j){*dest++=*source;*dest++=source[columns];++source;}
 }
}
void StageGrid::set_texture_bounds(float left,float top,float width,float height){
 if(!rows)return;
 float dx=width/(rows-1.f),dy=height/(columns-1.f);
 Vec cursor(0,0,0);cursor.y=top+frontend.sideTop[config];cursor.x=left+frontend.sideCenter[config];
 auto* point=static_cast<Vec*>(scratch);auto* vertex=static_cast<GridVertex*>(vertices);
 for(int row=0;row<rows;++row){
  for(int col=0;col<columns;++col){
   *point=cursor;vertex->position=cursor;
   vertex->u=point->x/float(frontend.settings.minWidth);vertex->v=point->y/float(frontend.settings.minHeight);
   if(vertex->u<0.f)vertex->u=0.f;if(vertex->v<0.f)vertex->v=0.f;
   vertex->w=1.f;vertex->color=0xffffffff;
   cursor.y+=dy;++point;++vertex;
  }
  cursor.x+=dx;cursor.y=top+frontend.sideTop[config];
 }
 pack_strips();
}
void StageGrid::set_position_bounds(float left,float top,float width,float height){
 if(!rows)return;
 float dx=width/(rows-1.f),dy=height/(columns-1.f);
 Vec cursor(left,top,0.f);
 auto* vertex=static_cast<GridVertex*>(vertices);auto* point=static_cast<Vec*>(scratch);
 for(int row=0;row<rows;++row){
  for(int col=0;col<columns;++col){
   *point=cursor;vertex->position=cursor;
   vertex->u=point->x/float(frontend.settings.minWidth);vertex->v=point->y/float(frontend.settings.minHeight);
   if(vertex->u<0.f)vertex->u=0.f;if(vertex->v<0.f)vertex->v=0.f;
   vertex->position.x+=float(graphics.regions.x);vertex->position.y+=float(graphics.regions.y);
   vertex->w=1.f;vertex->color=0xffffffff;
   cursor.y+=dy;++point;++vertex;
  }
  cursor.x+=dx;cursor.y=top;
 }
 pack_strips();
}
void StageProgram::advance_tracks() {
 for(int side=0;side<2;++side) {
  auto *mesh=meshes[side];if(!mesh)continue;
  if(meshMode==1){
  auto* pos=static_cast<Vec*>(mesh->scratch);
  float h=a[side],v=b[side];
  mesh->set_texture_bounds(-192.f,0.f,384.f,128.f);
  auto* vertex=static_cast<GridVertex*>(meshes[side]->vertices);
  for(int row=0;row<meshes[side]->rows;++row){
    for(int col=0;col<meshes[side]->columns;++col,++vertex,++pos){
      vertex->color=(vertex->color & 0xffffffu)|0xc0000000u;
      float amplitude=24.f-(float(col)*24.f)/float(meshes[side]->columns-1);
      float dx=stageSin(h)*amplitude,dy=stageSin(v)*amplitude;
      if(row && col && row!=meshes[side]->rows-1 && col!=meshes[side]->columns-1) {
       vertex->position.x+=dx;vertex->position.y+=dy;vertex->position.z=0;pos->z=0;
      }
      h=wrap(h+pi/4.7f);
    }
    v=wrap(v-pi/2.1f);
  }
  a[side]=wrap(a[side]+pi/64.f);b[side]=wrap(b[side]+pi/80.f);
  }else if(meshMode==2){
  auto* pos=static_cast<Vec*>(mesh->scratch);
  float h=a[side],v=b[side];
  mesh->set_texture_bounds(-192.f,0.f,384.f,448.f);
  auto* vertex=static_cast<GridVertex*>(meshes[side]->vertices);
  for(int row=0;row<meshes[side]->rows;++row){
    for(int col=0;col<meshes[side]->columns;++col,++vertex,++pos){
      vertex->color=(vertex->color & 0xffffffu)|0xc0000000u;
      float amplitude=24.f-(float(col)*24.f)/float(meshes[side]->columns-1);
      float dx=stageSin(h)*amplitude,dy=stageSin(v)*amplitude;
      if(row && col && row!=meshes[side]->rows-1 && col!=meshes[side]->columns-1) {
       vertex->position.x+=dx;vertex->position.y+=dy;vertex->position.z=0;pos->z=0;
      }
      h=wrap(h+pi/4.7f);
    }
    v=wrap(v-pi/2.1f);
  }
  a[side]=wrap(a[side]+pi/64.f);b[side]=wrap(b[side]+pi/80.f);
   auto &remaining=meshTime[side];if(remaining.slot)remaining.slot=0;remaining.previous=remaining.current;auto* scale=speed_slots[remaining.slot];if(!scale||(*scale>.99f&&*scale<1.01f)){++remaining.current;remaining.fraction+=1.f;}else{remaining.fraction+=*scale;remaining.current=int(remaining.fraction);}
  }
 }
}
struct StagePair {float x,y;};
struct StageEnemyEffect {unsigned char beforeCenter[0x48];Vec centerPoint;unsigned char beforeGrid[0x55cc-0x54];StageGrid*mesh;unsigned unknown;float mesh_radius,mesh_height;unsigned mesh_parameter;float phaseX,phaseY;unsigned char beforeSide[0x5638-0x55e8];unsigned side_index;__declspec(dllexport) void update_enemy_mesh();};
static_assert(__builtin_offsetof(StageEnemyEffect,mesh)==0x55cc&&__builtin_offsetof(StageEnemyEffect,side_index)==0x5638);
namespace {
inline unsigned char blend_vertex_channel(unsigned char channel,float ratio){
    return static_cast<unsigned char>(int(255.f-float(255-int(channel))*ratio));
}
}
void StageEnemyEffect::update_enemy_mesh(){
    if(!mesh)return;
    float radius=mesh_height;
    float horizontal_angle=phaseX,vertical_angle=phaseY;
    Vec *point=static_cast<Vec*>(mesh->scratch);
    if(mesh_radius>radius)mesh_height=2.f*game_speed.rate+radius;
    Vec center=centerPoint;
    mesh->set_texture_bounds((center.x-radius)-20.f,(center.y-radius)-20.f,radius*2.f+40.f,radius*2.f+40.f);
    center.x+=float(frontend.sideCenter[side_index]);
    center.y+=float(frontend.sideTop[side_index]);
    auto* vertex=static_cast<GridVertex*>(mesh->vertices);
    for(int row=0;row<mesh->rows;++row){
        for(int col=0;col<mesh->columns;++col){
            float dx=point->x-center.x,dy=point->y-center.y,dz=point->z-center.z;
            float radius_sq=radius*radius;
            float distance_sq=dx*dx+dy*dy;
            float inside=radius_sq-distance_sq;
            union Color {unsigned value;struct {unsigned char b,g,r,a;} channels;};
            if(inside>=0.f){
                float ratio=inside/radius_sq;
                Color &color=*reinterpret_cast<Color*>(&vertex->color); color.value=unsigned(mesh_parameter);
                color.channels.a=255;
                color.channels.r=blend_vertex_channel(color.channels.r,ratio);
                color.channels.g=blend_vertex_channel(color.channels.g,ratio);
                color.channels.b=blend_vertex_channel(color.channels.b,ratio);
                float mag=ratio*32.f;
                float length=float(runtime_sqrt(double((dx*dx+dy*dy)+dz*dz)));
                StagePair displace;
                if(float(std::bit_cast<float>(std::bit_cast<unsigned>(length)&0x7fffffffu))<.01f)displace={mag*dx,mag*dy};
                else displace={(dx/length)*mag,(dy/length)*mag};
                float x=float(runtime_sin(double(horizontal_angle)))*ratio*8.f+displace.x;
                float y=float(runtime_sin(double(vertical_angle)))*ratio*8.f+displace.y;
                vertex->position.x=x+vertex->position.x;
                vertex->position.z=0.f;
                vertex->position.y=y+vertex->position.y;point->z=0.f;
            }else{
                reinterpret_cast<Color*>(&vertex->color)->channels.a=0;
            }
            horizontal_angle=wrap(horizontal_angle+pi/32.f);
            vertical_angle=wrap(vertical_angle-pi/64.f);
            if(point->x<=0.f){vertex->position.x=1.f;point->x=1.f;}
            else if(point->x>=float(frontend.settings.minWidth)){vertex->position.x=float(frontend.settings.minWidth)-1.f;point->x=float(frontend.settings.minWidth)-1.f;}
            if(point->y<=0.f){vertex->position.y=1.f;point->y=1.f;}
            else if(point->y>=float(frontend.settings.minHeight)){vertex->position.y=float(frontend.settings.minHeight)-1.f;point->y=float(frontend.settings.minHeight)-1.f;}
            vertex->u=point->x/float(frontend.settings.minWidth);
            vertex->v=point->y/float(frontend.settings.minHeight);
            if(vertex->u<0.f)vertex->u=0.f;
            if(vertex->v<0.f)vertex->v=0.f;
            ++point;++vertex;
        }
    }
    phaseX=wrap((pi/16.f)*game_speed.rate+phaseX);
    phaseY=wrap((pi/32.f)*game_speed.rate+phaseY);
}

#include "stage_ripple.inl"
