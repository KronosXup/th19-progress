#include "beam_laser.h"
#include <array>
#include "area_platform.h"
#include "curve_laser.h"
#include "laser_manager.h"
#include "laser_families.h"
int LaserBeamInf::initialize(void *data) {
    packet=*static_cast<const BeamBirthPacket*>(data);
    state=3;task_frame=3;
    location=packet.origin;
    select_side(packet.side);
    extent=packet.width;heading=packet.length;
    variant=packet.appearance;serial=packet.variant;
    for(int i=0;i<512;++i)sample_extents[i]=extent;
    beam_width=1.f;elapsed=0.f;
    axis.support_404cf0();axis.select_beam_mode();
    return 0;
}
int LaserBeamInf::cancel(int,int keep) {
    if(!keep)bits.phase=1;
    return 0;
}

void rotate_xy(Vec *,const Vec *,float);
int LaserCurveInf::point_overlap(const Vec *point,float radius) {
    Vec local;local.clear();
    Vec rotated;rotated.clear();
    local=*point-location;
    rotate_xy(&rotated,&local,-heading);
    local.x=rotated.x-radius;
    local.y=rotated.y-radius;
    rotated.x+=radius;
    rotated.y+=radius;
    if(local.x>extent || local.y>beam_width/2.f || 0.f>rotated.x || -beam_width/2.f>rotated.y)return 0;
    return 2;
}

int LaserCurveInf::cancel(int, int budget) {
    if (budget && command_budget) return 0;
    Vec point{};
    CurvePosition *sample=positions;
    for(int i=0;i<packet.position_count;++i) {
        point=sample->position;
        if(i%3==0) {
            auto *bank=arena->view->support_40e210();
            int effect=212+2*packet.effect_variant;
            bank->support_40a490("bullet",effect,&point,0.f,-1,nullptr);
        }
        ++sample;
    }
    state=1;
    return 0;
}


bool curve_point_in_ellipse(float,float,float,float,float,float,float);
bool curve_point_in_polygon(float,float,float,float,int,float,float);
bool curve_point_in_star(float,float,float,float,int,float,float,float);
template<class Shape> int LaserCurveInf::mark_shape(Shape shape,int budget) {
    if(budget && command_budget)return 0;
    int hits=0;int i=0;unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    auto *sample=positions;
    for(i=0;i<packet.position_count;++i,++sample) {
        const Vec point=sample->position;
        if(!shape(point))continue;
        marks[i]=1;++hits;++arena->view->removed;
        if(i%10==0) {
            auto *bank=arena->view->support_40e210();
            const int effect=212+2*packet.effect_variant;
            bank->support_40a490("bullet",effect,&point,0.f,-1,nullptr);
        }
    }
    if(hits>=packet.position_count)bits.phase=1;
    else if(hits>0)divide_at_sections(marks,i);
    return hits;
}

int LaserCurveInf::contact15(const Vec *center,float major,float minor,float angle,int,int budget) {
    return mark_shape([&](const Vec &p){return curve_point_in_ellipse(p.x,p.y,center->x,center->y,major,minor,angle);},budget);
}

int LaserCurveInf::contact16(const Vec *center,float outer,float inner,float angle,int sides,int,int budget) {
    return mark_shape([&](const Vec &p){return curve_point_in_star(p.x,p.y,center->x,center->y,sides,outer,inner,angle);},budget);
}


int LaserCurveInf::contact13(const Vec *center,float radius,float angle,int sides,int,int budget) {
    return mark_shape([&](const Vec &p){return curve_point_in_polygon(p.x,p.y,center->x,center->y,sides,radius,angle);},budget);
}

int LaserCurveInf::contact(const Vec *center,float radius,int,int budget) {
    if(budget && command_budget)return 0;
    int hits=0;
    int i=0;
    Vec point{};
    unsigned char marks[512];
    clear_bytes(marks,0,sizeof(marks));
    radius*=radius;
    CurvePosition *sample=positions;
    for(i=0;i<packet.position_count;++i) {
        point=sample->position;
        if(center->squared_range(point)>radius) {++sample;continue;}
        marks[i]=1;
        ++hits;
        ++arena->view->removed;
        if(i%10==0) {
            auto *bank=arena->view->support_40e210();
            int effect=212+2*packet.effect_variant;
            bank->support_40a490("bullet",effect,&point,0.f,-1,nullptr);
        }
        ++sample;
    }
    if(hits>=packet.position_count)bits.phase=1;
    else if(hits>0)divide_at_sections(marks,i);
    return hits;
}


bool curve_point_in_rectangle(float,float,float,float,float,float,float);
int LaserCurveInf::contact11(const Vec *center,const Vec *size,float angle,int,int budget) {
    if(budget && command_budget)return 0;
    int hits=0;
    int i=0;
    Vec point(0.f,0.f,0.f);
    auto *marks=static_cast<unsigned char*>(::operator new(unsigned(packet.position_count)));
    if(!marks)return 0;
    clear_bytes(marks,0,unsigned(packet.position_count));
    auto *sample=positions;
    for(i=0;i<packet.position_count;++i,++sample) {
        point=sample->position;
        if(!curve_point_in_rectangle(center->x,center->y,size->x,size->y,angle,point.x,point.y))continue;
        marks[i]=1;++hits;++arena->view->removed;
        if(i%10==0) {
            auto *bank=arena->view->support_40e210();
            const int effect=212+2*packet.effect_variant;
            bank->support_40a490("bullet",effect,&point,0.f,-1,nullptr);
        }
    }
    if(hits>=packet.position_count)bits.phase=1;
    else if(hits>0)divide_at_sections(marks,i);
    ::operator delete(marks);
    return hits;
}


int LaserCurveInf::divide_at_sections(unsigned char *marks,int count) {
    int first=0;
    int run;
    while(first<packet.position_count && marks[first])++first;
    if(first) {
        run=0;
        for(int i=first;i<packet.position_count;++i,++run)marks[run]=marks[i];
        if(buffer_mode) {
            run=0;
            for(int i=first;i<packet.position_count;++i,++run)positions[run]=positions[i];
        }
        display_clock -= first;
        packet.position_count-=first;
        if(packet.position_count<4) {bits.phase=1;return 1;}
        first=0;
    }
    while(first<packet.position_count && !marks[first])++first;
    const int original_run=first;
    while(first<packet.position_count) {
        while(first<packet.position_count && marks[first])++first;
        if(first>=count)break;
        run=0;
        int begin=first;
        while(first<packet.position_count && !marks[first]) {++first;++run;}
        if(!buffer_mode && run>=4) {
            CurveBirthPacket child=packet;
            child.parent_samples=&sample_list.next;
            child.position_count=run;
            child.initial_fraction=display_clock.fraction_value()-float(begin);
            child.birth_effect=-1;
            child.lifetime=999;
            arena->lasers->create(2,&child);
        }
    }
    if(original_run>=4) {
        packet.position_count=original_run;
        shortened_lifetime=9999;
    } else {
        bits.phase=1;
    }
    return 0;
}


#include "curve_slot_guard.h"
void CurveAllocator::return_sample(CurveSample *sample){
    if(!sample)return;
    CurveSlotGuard guard;
    guard.acquire(curve_slot_mutexes.select(1));
    ::operator delete(sample);
    guard.finish();
}

void LaserPool::remove_task(TaskInf *task){
    if(!task)return;
    task->~TaskInf();
    CurveSlotGuard guard;
    guard.acquire(curve_slot_mutexes.select(1));
    ::operator delete(task);
    guard.finish();
}

