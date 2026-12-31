extern "C" double __cdecl runtime_tan(double);
float tangent(float f){return float(runtime_tan(double(f)));}
#include "prepare.h"
static inline void disable_fog(){
 if(graphics.fog){animation->flush();graphics.fog=0;Device*d=graphics.device;d->SetRenderState(28,0);}
}
template<bool useSplit> static inline void configure(Camera& style,int side){
 graphics.active=&style;int index=side<0?0:side;project_camera(graphics.active,&graphics.active->view[index]);apply_view(graphics.active);
 Device*d=graphics.device;d->SetViewport(&graphics.active->view[index]);
 float adjust=0;
 if(useSplit){if(side<0)adjust=0.f;else if(side==0)adjust=(play_width/half_unit+left_x-center_x)*game_scale;else adjust=(play_width/half_unit+right_x-center_x)*game_scale;}
 Manager*m=animation;
 if(useSplit)m->offset.x=float(graphics.active->offset.x)+adjust;else m->offset.x=float(graphics.active->offset.x);
 m->offset.y=float(graphics.active->offset.y);m->clip.x=graphics.active->clip[index].x;m->clip.y=graphics.active->clip[index].y;graphics.side=side;
 graphics.refresh();graphics.stage(23,8);
}
template<int first> inline void prepare_standard(Manager* self,int side) {
     int band=first+side;if(self->cached==band)return;
     f_405690(0,side);disable_fog();self->cached=band;
  }
  void Manager::f_4cc030(int layer,int side){
 if(layer==39){f_405690(3,side);disable_fog();cached=side+1;return;}
 if(layer==41||layer==42){graphics.mode(3);disable_fog();cached=13;return;}
 if(layer<=2||(layer>=37&&layer<=40)){cached=0;return;}
 if(layer<=5){prepare_standard<1>(this,side);return;}
 if(layer<=11){prepare_standard<3>(this,side);return;}
 if(layer<=19){prepare_standard<5>(this,side);return;}
 if(layer<=23){if(cached!=side+7)configure<true>(graphics.cameras[1],side);return;}
 if(layer<=25){if(cached!=9){graphics.mode(1);graphics.refresh();graphics.stage(23,8);animation->clip={0,0};cached=9;}return;}
 if(layer<=31||(layer>=34&&layer<=36)||(layer>=43&&layer<=46)||(layer>=49&&layer<=51)){if(cached!=10){graphics.mode(2);graphics.refresh();graphics.stage(23,8);animation->clip={0,0};cached=10;}return;}
 if(layer<=33||(layer>=47&&layer<=48)){if(cached!=side+11){configure<false>(graphics.cameras[2],side);animation->clip={0,0};cached=side+11;}}
}

void __stdcall f_405690(int mode,int side){
 Camera &selected=graphics.cameras[mode];graphics.active=&selected;int i=side<0?0:side;project_camera(graphics.active,&graphics.active->view[i]);apply_view(graphics.active);
 graphics.device->SetViewport(&graphics.active->view[i]);
 float adjust;
 if(side<0)adjust=0.f;else if(side==0)adjust=(play_width/half_unit+left_x)-center_x;else adjust=(play_width/half_unit+right_x)-center_x;
 Manager &m=*animation;m.offset.x=float(graphics.active->offset.x)+adjust;m.offset.y=float(graphics.active->offset.y);
 m.clip.x=graphics.active->clip[i].x;m.clip.y=graphics.active->clip[i].y;graphics.side=side;
}

void __stdcall project_camera(Camera* cam,View* v){
 const float distance=float(v->height/2u)/tangent(cam->fov/2.f);const float cy=float(v->height)/2.f+float(v->y);const float cx=float(v->width)/2.f+float(v->x);Vec3 eye;eye.x=cx;eye.y=cy;eye.z=distance;const float target_x=float(cam->activeView.width)/2.f+float(cam->activeView.x);const float target_y=float(cam->activeView.height)/2.f+float(cam->activeView.y);Vec3 at;at.x=target_x;at.y=target_y;at.z=0.f;const Vec3 up={0,-1,0};
 matrix_look(&cam->look,&eye,&at,&up);
 matrix_persp(&cam->projection,cam->fov,float(v->width)/float(v->height),1.f,10000.f);
}

void Graphics::mode(int n) {
    active=&cameras[n];project_camera(active,&active->activeView);apply_view(active);
    device->SetViewport(&active->main);
    animation->offset.x=float(active->offset.x);animation->offset.y=float(active->offset.y);
    animation->clip=active->wholeSize;side=0;
}

#include "creation.inl"
int Group::f_4cc840(int layer) {
    int count = 0;
    check.initialize(this);
    Link *cursor = &check;
    for (Link *p = second.head; p;) {
        Link *next = p->next;
        Object *o = static_cast<Object *>(p->object);
        if (!o->state) {
            int k = o->layer;

                if (k >= 29 && k <= 36)
                    k += 15;
                else
                    k = (k == 26) ? 43 : 45;
                        if (k == layer) {
                o->selected.initialize(o);
                o->selected.after(cursor);
                cursor = &o->selected;
                ++count;
            }
        }
        p = next;
    }
    return count;
}

int Group::f_4cc8e0(int layer) {
    int count = 0;
    check.initialize(this);
    Link *cursor = &check;
    for (Link *p = first.head; p;) {
        Link *next = p->next;
        Object *o = static_cast<Object *>(p->object);
        if (!o->state) {
            int k = o->layer;

                if (k >= 44 && k <= 51)
                    k -= 15;
                else if (k == 43)
                    k = 26;
                        if (k == layer) {
                o->selected.initialize(o);
                o->selected.after(cursor);
                cursor = &o->selected;
                ++count;
            }
        }
        p = next;
    }
    return count;
}

void Group::submit_all() {
    for (Link *p = check.next; p;) {
        Link *next = p->next;
        animation->submit(static_cast<Object *>(p->object));
        ++animation->count;
        p = next;
    }
}
int Manager::route(int layer) {
    CreationLock hold(creation_guard);
    for (int side = 0; side < 2; side++) {
        Group &g = groups[side];
        if (g.f_4cc8e0(layer)) {
            f_4cc030(layer, side);
            g.submit_all();
        }
        if (g.f_4cc840(layer)) {
            f_4cc030(layer, side);
            g.submit_all();
        }
    }
    return 1;
}

#include "callbacks.inl"

struct SideDrawing {u8 preceding[0x4c80];int side;};
__declspec(dllexport) int f_50b0b0(SideDrawing *object){Manager *m=animation;int side=object->side,layer=side+3;if(m->cached==layer)return 1;f_405690(0,side);disable_fog();m->cached=layer;return 1;}
