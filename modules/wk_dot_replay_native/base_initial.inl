#include "cold_fields.h"
Initial::Initial() {
    using namespace cold;
    clock(saved); resume=0;layer=0;file=0;other_file=0;index=0;script=0;position=0;
    vector(pos);vector(angle);vector(spin);
    pair(stretch);pair(secondary);pair(grow);pair(pivot);width=0;height=0;pair(scroll);
    std::memset(&glyph_pivot,0,sizeof(glyph_pivot));
    transition(path);transition(color);scalar(alpha);transition(rotate);
    transition(phase);transition(size_a);transition(size_b);transition(slide);transition(tint);
    transition(opacity);scalar(pan);scalar(tilt);
    x0=0;x1=0;y0=0;y0_copy=0;
    x0_copy=0;y1=0;x1_copy=0;y1_copy=0;u=0;v=0;
    std::memset(&base,0,sizeof(base));std::memset(&scaled,0,sizeof(scaled));
    interrupt=0;pose_start=0;script_id=0;
    for(auto &i:integers)i=0;
    for(auto &f:values)f=0;
    vector(extra);a0=0;a1=0;range_0=0;range_1=0;modulus=0;vector(offset);
    blue=green=red=alpha_value=blue2=green2=red2=alpha2=0;
    static_cast<Switches&>(*this)={};
    std::memset(h0,0,sizeof(h0));
}

