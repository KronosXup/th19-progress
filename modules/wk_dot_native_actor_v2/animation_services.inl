// Both stock update phases start with a checked object. The rest of those phases
// use the external animation/collision system and are not supplied by this character module.
extern "C" {extern int (__cdecl *role_active_visual_phase)(Enemy *,Object *);
extern void (__cdecl *role_attached_mesh_phase)(Enemy *,ArrivalAttachment *);}
int Enemy::update_animation_selection(){
    Object *visual=handles[0].resolve(animation);
    if(!visual)return 0;
    return role_active_visual_phase(this,visual);
}
void Enemy::update_auxiliary_effects(){
    if(attachment)role_attached_mesh_phase(this,attachment);
}
