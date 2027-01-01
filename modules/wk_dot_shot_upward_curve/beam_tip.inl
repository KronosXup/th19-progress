
int PanelOwner::support_40ff90() {
    for(int i=0;i<1024;++i) {
        int old=cursor;cursor=(cursor+1)%1024;
        if (!tracked[cursor].v || animation->lookup(tracked[cursor]))return old;
    }
    return -1;
}
void Object::support_40e160(int n,int method,const Vec *a,const Vec *b) {
    path.frames=n;path.method=method;path.first=*a;path.last=*b;path.current=*a;start(path.time);
}
int AttackSlot::support_54cd70(const Vec *point,const float *dimensions,float rotation,float radius) {
    const RegionRecipe &rule=beam_recipe(*this);
    mode=1;
    if (!power) { animation->support_4cb830(display,2);power=1; }
    auto *field=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token);
    if (!field)return 0;
    if (!dimensions) {
        float near,far;
        clip_circle(&near,&far,&motion.pos,motion.heading.value,point,field->height/2.f+radius);
        width=near+8.f;
        if(width<0.f)width=0.f;
        field->width=width;
    } else {
        Vec near{},far{};
        if(intersect_rectangle(&near,&far,&motion.pos,motion.heading.value,point->x,point->y,dimensions[0]+field->height,dimensions[1]+field->height,rotation)){
            const float delta=support_403b70(angle_from_shot(motion.pos,near),motion.heading.value);
            const float x=near.x-motion.pos.x,y=near.y-motion.pos.y;
            width=(float(runtime_abs(delta))<pi/2.f?support_405000(y*y+x*x):0.f)+8.f;
            if(width<0.f)width=0.f;
            field->width=width;
        } else {
            const float x=point->x-motion.pos.x,y=point->y-motion.pos.y;
            width=support_405000(y*y+x*x)-24.f;
            if(width<0.f)width=0.f;
            field->width=width+16.f;
        }
    }
    if(life.current!=life.previous && !(life.current&1)) {
        Vec at{},towards{};
        ring_polar(&at,motion.heading.value,width);at+=motion.pos;
        ring_polar(&towards,motion.heading.value,64.f);
        at.z=0.f;
        Handle effect;
        bank->support_4cb960(&effect,bank->number,rule.impact_script,&at,0.f,-1,0,nullptr);
        auto *panel=context->panel;const int k=panel->support_40ff90();
        if(k!=-1 && k<1024)panel->tracked[k]=effect;
        if (auto *o=animation->find_now(effect))o->set_rotation(motion.heading.value);
        animation->lookup(effect)->support_40e160(20,4,&shot_origin,&towards);
    }
    if(life.current!=life.previous && life.current%4==0){
        if(auto *field=drop_sides[(actor_token&0xf0000)!=0].actors->lookup(actor_token))return field->value;
    }
    return 0;
}
static_assert(__builtin_offsetof(RegionRecipe,impact_script)==0x2e && __builtin_offsetof(PanelOwner,tracked)==0x24);
