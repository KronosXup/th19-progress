void StageProgram::start_fog(int d,int m,const StageFog& goal){fogTrack.frames=d;fogTrack.method=m;fogTrack.first=localCamera.fog;fogTrack.last=goal;fogTrack.time.assign(0);}
extern "C" double __cdecl runtime_sin(double), __cdecl runtime_cos(double);
static float stageSin(float t){return float(runtime_sin(t));}
static float stageCos(float t){return float(runtime_cos(t));}
int StageProgram::advance_script(){
 
 for(;;){auto &i=*reinterpret_cast<const StageInstruction*>(owner->script+cursor);if(i.frame>clock.current){clock++;break;}auto *w=i.words();
 switch(i.operation){
 case 0:goto sample_view;
 case 1:clock.assign(w[1]);cursor=w[0];continue;
 case 2:localCamera.jitter[2]=localCamera.origin;localCamera.origin=i.vector(0);localCamera.jitter[2]={localCamera.origin.x-localCamera.jitter[2].x,localCamera.origin.y-localCamera.jitter[2].y,localCamera.origin.z-localCamera.jitter[2].z};break;
 case 3:eyeTrack.start(w[0],w[1],localCamera.origin,i.vector(2));break;
 case 4:localCamera.target=i.vector(0);break;
 case 5:lookTrack.start(w[0],w[1],localCamera.target,i.vector(2));break;
 case 6:localCamera.up=i.vector(0);break;
 case 7:localCamera.distance=i.scalar(0);break;
 case 8:localCamera.fog=fogAt(i,0);break;
 case 9:start_fog(w[0],w[1],fogAt(i,2));break;
 case 10:eyeTrack.hermite(w[0],localCamera.origin,i.vector(2),i.vector(5),i.vector(8));break;
 case 11:lookTrack.hermite(w[0],localCamera.target,i.vector(2),i.vector(5),i.vector(8));break;
 case 12:shakeType=static_cast<unsigned char>(w[0]);if(!shakeType)localCamera.offset={0,0,0};if(shakeType==6)shakePhase.assign(0);else shakeTimer.assign(0);if(shakeType==2)shakeTimer.assign(512);break;
 case 13:scriptClearColor=w[0];break;
 case 14:{
  int slot=w[0],id=w[1];auto &s=sprites[slot];
  if(id>=0){s.reset_payload();owner->bank->install(&s,id);}
  else if(id==-1){s.position=-1;s.active=0;}
  else if(id==-2)s.active=0;
  layer[slot]=w[2];break;
 }
 case 17:{
  meshMode=w[0];
  for(int k=0;k<2;k++){
   StageGridOwner::release_grid(&meshes[k]);meshes[k]=nullptr;intensity[k]=112;spread[k]=192;meshState[k]=-1;
   a[k]=0;b[k]=0;meshTime[k].assign(0);animation->pool=k;
   if(intensity[k]>0){int r=17,c=(meshMode==1?7:17),m=0;debug_memory_resource mem;std::pmr::polymorphic_allocator<StageGrid> a(&mem);meshes[k]=a.new_object<StageGrid>(r,c,m,k);}
  }
  break;
 }
 case 19:{
  int code=static_cast<int>(static_cast<unsigned>(w[0])+7);auto* scene=owner;if(auto *p=scene->objects){for(int k=0;k<scene->header->objects;++k,++p){p->signal(code);p->advance();}}
  for(auto&o:scene->stage.sprites){o.signal(code);o.advance();}
  break;
 }

 case 18:upTrack.start(w[0],w[1],localCamera.up,i.vector(2));break;
 case 20:stateTail[0]=i.scalar(0)*i.scalar(0);break;
 case 21:distanceTrack.start(w[0],w[1],localCamera.distance,i.scalar(2));break;
 default:break;
 }
 cursor+=i.bytes;
 }

sample_view:

 if(lookTrack.frames)localCamera.target=lookTrack.support_4037e0();
 if(eyeTrack.frames)localCamera.origin=eyeTrack.support_4037e0();
 if(fogTrack.frames)localCamera.fog=fogTrack.f_40bed0();
 if(upTrack.frames)localCamera.up=upTrack.support_4037e0();
 if(distanceTrack.frames)localCamera.distance=distanceTrack.support_402c30();
 
 const int frame=shakeTimer.current;
 const float time=shakeTimer.fraction;
 int period=2048,restart=1024;
 switch(shakeType){
 case 1:{
   float weight=frame<512?time/512.f:1.f;
   float angle=wrap(time*pi*2.f/1024.f);
   localCamera.offset.x=stageSin(angle)*-10.f*weight;
   localCamera.offset.z=stageSin(wrap(angle*2.f))*-10.f*weight;
   localCamera.up.x=-stageSin(angle)*.01f*weight;
   localCamera.targetShift.x=-localCamera.offset.x/2.f;localCamera.targetShift.z=-localCamera.offset.z/2.f;break;
 }
 case 2:case 4:{
   float angle=wrap(time*pi*2.f/(512.f*6.f));localCamera.up.x=-stageSin(angle);
   localCamera.up.z=shakeType==2?stageCos(angle):-stageCos(angle);period=3072;restart=0;break;
 }
 case 3:case 6:{
   float angle=wrap(float(frame%1024)*pi*2.f/1024.f);
   float amp=shakeType==3?(frame<1024?time*80.f/1024.f:80.f):
         (shakePhase.current<512?(1.f-shakePhase.fraction/512.f)*80.f:0.f);
   localCamera.offset.x=stageSin(angle)*amp;localCamera.offset.y=0;localCamera.offset.z=0;localCamera.targetShift.x=-localCamera.offset.x/10.f;
   break;
 }
 case 5:{
   float angle=wrap(float(frame%1024)*pi*2.f/1024.f);
   localCamera.offset.z=stageSin(angle)*-50.f*(frame<512?time/512.f:1.f);break;
 }
 case 9:{
   float angle=time*pi*2.f/2048.f-pi;
   localCamera.offset.x=stageSin(angle)*70.f;localCamera.offset.z=stageSin(wrap(angle*2.f))*200.f;
   localCamera.up.x=-stageSin(angle)*.1f;restart=0;break;
 }
 case 10:case 11:{
   bool broad=shakeType==10;int n=broad?1024:512;
   float angle=time*pi*2.f/float(n)-pi;localCamera.offset.x=stageSin(angle)*(broad?-50.f:-15.f);
   localCamera.up.x=-stageSin(angle)*(broad?.1f:.01f);period=n;restart=0;break;
 }
 default:return 0;
 }
 shakeTimer++;if(shakeType==6)shakePhase++;
 if(shakeTimer.current>=period)shakeTimer.set(restart);
return 0;
}
