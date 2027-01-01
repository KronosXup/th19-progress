#pragma once
#include "vars.h"
struct CurveSample {
    CurveSample();
    CurveSample* next;
    CurveSample* previous;
    float start,end;
    int mode;
    Vec direction,origin;
    float heading,speed,acceleration,turn;
    __declspec(dllexport) void sample_at(Vec *position,float *pace,float *angle,float time) const;
    __declspec(dllexport) void sample_previous(Vec *position,float *pace,float *angle,const Vec *next_position,float next_speed,float next_heading,float time) const;
    __declspec(dllexport) void resolve_at(Vec *position,float *pace,float *angle,const Vec *next_position,float next_speed,float next_heading,float time,int backwards) const;
};
static_assert(__builtin_offsetof(CurveSample,origin)==0x20 && __builtin_offsetof(CurveSample,turn)==0x38);
struct CurveAllocator { void return_sample(CurveSample* sample); };
extern "C" CurveAllocator* curve_allocator;
