#pragma once
#include "laser_visual.h"
struct BeamBirthPacket {
    Vec origin;
    unsigned char before_length[0x18-0xc];
    float length;
    unsigned char before_width[4];
    float width;
    unsigned char before_variant[4];
    int variant, appearance;
    unsigned char before_flags[8]; unsigned flags; unsigned char to_side[0x45c-0x3c];
    int side;
};
static_assert(sizeof(BeamBirthPacket)==0x460);
class LaserBeamInf : public LaserDataInf {
    BeamBirthPacket packet;
    LaserVisual axis;
    float elapsed, sample_extents[512]; unsigned char remaining_beam_state[0x800];
public:
    int initialize(void*) override;
    void persistent(unsigned) override;
    int cancel(int,int) override;
    ~LaserBeamInf() override = default;
};
