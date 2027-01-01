#pragma once
#include "laser_base.h"
class LaserVisual: public Object {
public: void select_beam_mode();
    const Entry &sprite(Manager *m) const {return m->resources[other_file]->entries[index];}
    void size_for_laser(float width,float length) {
        const int file=other_file,sprite_index=index;
        Manager *const manager=animation;
        stretch.x=width/manager->resources[file]->entries[sprite_index].w;
        size_dirty=1;stretch.y=length/manager->resources[file]->entries[sprite_index].h;
    }
    void pose_and_draw(const Vec& origin,float angle){
        memcpy(&pos,&origin,sizeof(origin));
        const float orientation=wrap(pi/2.f+angle);
        Manager &renderer=*animation;
        set_rotation(orientation);
        renderer.render_object(this);
    }
    void draw_at(const Vec& origin){
        memcpy(&pos,&origin,sizeof(origin));
        animation->render_object(this);
    }
    void set_graze(int count) {
        contact_flag=1;red2=255;alpha2=255;
        green2=static_cast<u8>(bounds::clamp((104-count)*2,96,240));blue2=128;
    }
    ~LaserVisual(){release_vm_storage();}
};
static_assert(sizeof(LaserVisual)==0x634);
