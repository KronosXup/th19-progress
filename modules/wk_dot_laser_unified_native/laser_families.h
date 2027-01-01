#pragma once
#include "laser_visual.h"
#include "laser_packets.h"
class LaserLineInf : public LaserDataInf {
    LineFieldLaser reflected;LaserVisual head,middle,tail;
    void spawn_from_wall(const Vec &tip,float x1,float y1,float x2,float y2,bool vertical);
public: int cancel(int,int) override; int contact13(const Vec*,float,float,int,int,int) override; int contact16(const Vec*,float,float,float,int,int,int) override; int contact15(const Vec*,float,float,float,int,int) override; int contact(const Vec*,float,int,int) override; int divide_at_sections(unsigned char*,int) override; int point_overlap(const Vec*,float) override; int contact10(const Vec*,const Vec*,float,int,int,int*) override; int contact11(const Vec*,const Vec*,float,int,int) override; int initialize(void*) override; int suspend(int) override; void update() override; int accelerate() override; int accelerate_alternate() override; int advance_field_motion() override; int refresh_contact(LaserHitbox*) override; int step() override; int draw() override; int detach() override {return 0;} int reflect_at_field_edges() override; int turn_in_steps() override; ~LaserLineInf() override = default;
};
class LaserInfiniteInf : public LaserDataInf {
    InfiniteFieldLaser packet;unsigned pose_phase;LaserVisual near_end,far_end;
public: void place(const Vec& p) override{LaserDataInf::place(p);packet.position=location;}
    int cancel(int,int) override; int contact13(const Vec*,float,float,int,int,int) override; int contact16(const Vec*,float,float,float,int,int,int) override; int contact15(const Vec*,float,float,float,int,int) override; int contact(const Vec*,float,int,int) override; int divide_at_sections(unsigned char*,int) override; int point_overlap(const Vec*,float) override; int contact10(const Vec*,const Vec*,float,int,int,int*) override; int contact11(const Vec*,const Vec*,float,int,int) override; int suspend(int) override; int initialize(void*) override; void update() override; int advance_field_motion() override; int refresh_contact(LaserHitbox*) override; int draw() override; int step() override; int detach() override {return 0;}
    ~LaserInfiniteInf() override = default;
};
