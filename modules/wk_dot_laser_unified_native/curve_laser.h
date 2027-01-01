#pragma once
#include "laser_visual.h"
#include "curve_pool.h"
#include "field_types.h"
struct CurvePosition { Vec position; Vec velocity; float heading,length; };
static_assert(sizeof(CurvePosition)==0x20);
struct CurveBirthPacket {
    Vec origin; float initial_heading,initial_width,initial_speed; int appearance;
    int effect_variant, position_count;
    float origin_shift; unsigned before_commands;
    std::array<FieldDirective,24> motion_program;
    int birth_effect;
    int turn_notice; int initial_command;
    CurveSample **parent_samples;
    float initial_fraction;
    int lifetime;
    int initial_buffer_mode,side;
};
static_assert(sizeof(CurveBirthPacket)==0x46c);
class LaserCurveInf : public LaserDataInf {
    CurveBirthPacket packet; LaserVisual first,last;
    float contact_scale=1.1f; int shortened_lifetime,buffer_mode; CurvePosition *positions; void *indices;CurveSample sample_list;
    unsigned char curve_state[0x19b0-0x1970-sizeof(CurveSample)];
    template<class Shape> int mark_shape(Shape shape,int budget);
public:
    int initialize(void *data) override;
    int draw() override;
    int step() override;
    int detach() override;
    int point_overlap(const Vec*,float) override;
    int contact13(const Vec*,float,float,int,int,int) override;
    int contact15(const Vec*,float,float,float,int,int) override;
    int contact16(const Vec*,float,float,float,int,int,int) override;
    int contact10(const Vec*,const Vec*,float,int,int,int*) override;
    int contact11(const Vec *center,const Vec *size,float angle,int,int budget) override;
    int cancel(int,int) override;
    int suspend(int check_only) override;
    int refresh_contact(LaserHitbox *out) override;
    int advance_field_motion() override;
    CurveSample *append_segment(float time);
    void update() override;
    int accelerate() override;
    int reserved24() override;
    int turn_in_steps() override;
    int reserved31() override;
    int reserved32() override;
    int contact(const Vec*,float,int,int) override;
    int divide_at_sections(unsigned char*,int) override;
    ~LaserCurveInf() override;
};
static_assert(sizeof(LaserCurveInf)==0x19b0);
