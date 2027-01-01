#include "cold_fields.h"
Object::Object() noexcept : handle{},slot(0),list(nullptr) {
    using namespace cold;
    deferred=nullptr;pending_count=0;parent=nullptr;related=nullptr;delay=0;buffer=nullptr;size=0;state=0;options=0;
    kind=0;dimensions.x=0;draw_layer=0;dimensions.y=0;dimensions.z=0;
    vector(center);vector(local_offset);pair(span);
    std::memset(&rendered,0,sizeof(rendered));
    post=0;update=0;prepare=0;on_draw=0;on_delete=0;on_signal=0;on_hit=0;callback=0;
    vector(world);actor_data=nullptr;std::memset(j2,0,sizeof(j2));vector(combined);
}
