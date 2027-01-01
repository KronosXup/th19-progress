#pragma once
#include "vars.h"
#include "draw.h"
extern "C" void *__cdecl clear_bytes(void *,int,unsigned);
template <class T,unsigned N> inline void fill_slots(T (&items)[N],const T &value);
class LaserInf;
class LaserDataInf;using Laser=LaserDataInf;using Node=Hook<LaserDataInf>;
#include "laser_motion.h"
extern "C" void *__cdecl memcpy(void *, const void *, unsigned);
struct LaserCommandMask {
    unsigned low,high;
    unsigned long long get() const { unsigned long long v;memcpy(&v,this,8);return v; }
    void toggle(unsigned long long b){auto v=get()^b;memcpy(this,&v,8);}
    void enable(unsigned long long bits){auto v=get()|bits;memcpy(this,&v,sizeof(v));}
    void clear(unsigned long long bits) {
        unsigned long long active;
        memcpy(&active,this,sizeof(active));
        active &= ~bits;
        memcpy(this,&active,sizeof(active));
    }
};
struct LaserHitbox {
    LaserHitbox(){clear_bytes(this,0,sizeof(*this));}
 Vec center,axis;
 float reach,width,depth,heading,previous_heading,pace;
 unsigned group,layer,flags;
};
static_assert(sizeof(LaserHitbox)==60);
class LaserDataInf { public:
    LaserDataInf():age{} {age.assign(0);}
    virtual void place(const Vec& p) { location=p; }
    virtual void offset_position(float,Vec*) {}
    virtual void update() {}
    virtual void persistent(unsigned) {}
    virtual int refresh_contact(LaserHitbox*) {return 0;}
    virtual int initialize(void*) {return 0;}
    virtual int advance_field_motion(){return 0;}
    virtual int step(){return 0;}
    virtual int draw(){return 0;}
    virtual int detach() {link.detach();return 0;}
    virtual int contact10(const Vec*,const Vec*,float,int,int,int*){return 0;}
    virtual int contact11(const Vec*,const Vec*,float,int,int){return 0;}
    virtual int contact(const Vec*,float,int,int){return 0;}
    virtual int contact13(const Vec*,float,float,int,int,int){return 0;}
    virtual int divide_at_sections(unsigned char*,int){return 0;}
    virtual int contact15(const Vec*,float,float,float,int,int){return 0;}
    virtual int contact16(const Vec*,float,float,float,int,int,int){return 0;}
    virtual int cancel(int,int){return 0;}
    virtual int reserved18(int,int,int,int){return 0;}
    virtual int point_overlap(const Vec*,float){return 0;}
    virtual int suspend(int){return 0;}
    virtual int reserved21(){return 0;}
    virtual int accelerate(){return 0;}
    virtual int accelerate_alternate(){return 0;}
    virtual int reserved24(){return 0;}
    virtual int turn_in_steps(){return 0;}
    virtual int reserved26(){return 0;}
    virtual int reserved27(){return 0;}
    virtual int reflect_at_field_edges(){return 0;}
    virtual int reserved29(){return 0;}
    virtual int reserved30(){return 0;}
    virtual int reserved31(){return 0;}
    virtual int reserved32(){return 0;}
    virtual int reserved33(){return 0;}
    virtual ~LaserDataInf();
    int score_contact_samples(const Vec*,const Vec*,float,int,int*,bool);
    void select_side(int index);
    unsigned category;
    Hook<LaserDataInf> link;
    void advance_on(LaserInf &owner);
    union { unsigned field; struct FieldBits {unsigned contacted:1,phase:2,sleeping:1,rest:28;} bits; };
    int state, task_frame; Clock age;
    Clock spawn_clock;Clock display_clock;Vec location,velocity;float heading,extent;
    float beam_width,pace,end_only,field_scale,speed_scale;int serial;LaserMotionProgram command;
    int command_cursor; unsigned script_phase;LaserCommandMask enabled_commands;
    unsigned timing_flags,shot_flags;int command_repeats; Clock outside_grace,inside_grace; int command_budget; unsigned field_tint,contact_option;void *storage;int storage_count,storage_phase;int appearance,variant,field_side;DropSide *arena;u8 suffix[4];
};
static_assert(sizeof(LaserDataInf)==0x888);
