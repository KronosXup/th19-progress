
inline FrameLinkT<SpawnContext>* LiveActors::first_scan(){
 if(cursors[level]){++level;if(level>=4)level=3;}
 auto *n=head.next;if(n)cursors[level]=n->next;else cursors[level]=nullptr;return n;
}
inline FrameLinkT<SpawnContext>* LiveActors::advance_scan(){
 auto *n=cursors[level];if(n)cursors[level]=n->next;return n;
}
inline void LiveActors::finish_scan(){cursors[level]=nullptr; if(level>0)--level;}
SpawnContext *ArrivalManager::lookup(unsigned id){
 if(!id)return nullptr;
 for(auto *n=enemies.first_scan();n;n=enemies.advance_scan())if(n->item->enemy.id==id){enemies.finish_scan();return n->item;}
 enemies.finish_scan();return nullptr;
}
TargetId * ArrivalManager::nearest_target(TargetId *out,const Vec &pos,float radius){
 float closest = radius * radius; SpawnContext *winner=nullptr;
 for(auto *n=enemies.first_scan();n;n=enemies.advance_scan()){
   auto *owner=n->item;const Enemy &e=owner->enemy;
   if(e.render_flags & 0x21)continue;
   if(!(e.status_flags&0x700000))continue; if(e.status_flags&0x80c00)continue;
   float dy=pos.y-e.world.pos.y,dx=pos.x-e.world.pos.x; float distance=dx*dx+dy*dy;
   if(distance<closest){closest=distance;winner=owner;}
 }
 enemies.finish_scan();
out->value=0;if(winner)out->value=winner->enemy.id;else out->value=0;return out;}
TargetId * ArrivalManager::nearest_across_fields(TargetId *out,const Vec &pos,float radius){
 float closest = radius * radius; SpawnContext *winner=nullptr;
 for(auto *n=enemies.first_scan();n;n=enemies.advance_scan()){
   auto *owner=n->item;const Enemy &e=owner->enemy;
   if(e.render_flags & 0x21)continue;
   if(e.status_flags&0xc00)continue;
   float dy=pos.y-e.world.pos.y,dx=pos.x-e.world.pos.x; float distance=dx*dx+dy*dy;
   if(distance<closest){closest=distance;winner=owner;}
 }
 enemies.finish_scan();
out->value=0;if(winner)out->value=winner->enemy.id;else out->value=0;return out;}
extern "C" __declspec(dllexport) unsigned select_actor_target(ArrivalManager *m,const Vec*p,float radius,bool special) {
TargetId id; if(special)m->nearest_target(&id,*p,radius);else m->nearest_across_fields(&id,*p,radius);return id.value;}
float vector_bearing(float y,float x);
float vector_bearing(float y,float x){return float(runtime_atan2(y,x));}

extern "C" {extern const float shot_negative_pi,shot_seek_radius;}
struct ShotAngle {
   static inline float normalized(float v){
       if(v>ecl_motion_pi){
           int n=0; do{v-=ecl_motion_pi*ecl_motion_two;if(n++>32)break;}while(v>ecl_motion_pi);
       }else if(v<shot_negative_pi){
           int n=0; do{v+=ecl_motion_pi*ecl_motion_two;if(n++>32)break;}while(v<shot_negative_pi);
       } return v;
   }
};
int CharacterShot::advance_tracking_shot(int){
TargetId id;side->manager->nearest_across_fields(&id,position,shot_seek_radius);
 if(id.value){
   SpawnContext *target=nullptr;auto*m=arrival_sides[0].manager;
   if(m)target=m->lookup(id.value);
   if(!target){m=arrival_sides[1].manager;if(m)target=m->lookup(id.value);}
   const Vec&p=target->enemy.world.pos;
   heading=ShotAngle::normalized(vector_bearing(p.y-position.y,p.x-position.x));
 }else heading=ShotAngle::normalized(shot_negative_pi/ecl_motion_two);
 return 0;
}
