#include "cold_fields.h"
Object::Object() noexcept : handle{},slot(0),list(nullptr) {
    using namespace cold;
    deferred=nullptr;pending_count=0;parent=nullptr;related=nullptr;delay=0;buffer=nullptr;size=0;state=0;options=0;
    kind=0;corners[0].x=0;corners[1].x=0;corners[0].y=0;corners[0].z=0;
    corners[1].y=0;corners[1].z=0;corners[2].x=0;corners[2].y=0;corners[2].z=0;corners[3].x=0;corners[3].y=0;corners[3].z=0;
    std::memset(&rendered,0,sizeof(rendered));
    post=0;update=0;prepare=0;on_draw=0;on_delete=0;on_signal=0;on_hit=0;callback=0;
    vector(world);actor_data=nullptr;std::memset(&resolved,0,sizeof(resolved));vector(combined);
}
