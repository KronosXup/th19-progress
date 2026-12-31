#pragma once
struct CurveSample {CurveSample* next;};
struct CurveAllocator { void return_sample(CurveSample* sample); };
extern "C" CurveAllocator* curve_allocator;
