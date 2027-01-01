#include "laser_base.h"
#include <mutex>
// std::mutex::lock uses std::_Throw_Cpp_error in the stock headers.
// As in the rest of the harness, OS exception transport is an observation boundary.
inline void acquire_laser_storage(Lock &m) {
    if(enter(&m))std::_Throw_Cpp_error(5);
    if(m.depth==0x7fffffff){--m.depth;std::_Throw_Cpp_error(6);}
}
void LaserDataInf::select_side(int index) {field_side=index;arena=&drop_sides[index];}
LaserDataInf::~LaserDataInf(){
    if(void *p=storage){acquire_laser_storage(allocation_mutex());::operator delete(p);leave(&allocation_mutex());storage=nullptr;}
}

#include "laser_manager.h"
extern "C" __declspec(dllexport) int laser_rectangle(LaserInf *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}

extern "C" __declspec(dllexport) int laser_contact(LaserInf *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->support_530c60(point, radius, 0, arg);
}

// Mirror the observed client domains. No linked entry point is supplied by a probe.
extern "C" __declspec(dllexport) int laser_contact15(LaserInf *list, const Vec *p, float a, float b, float c) {
    return list->support_530180(p, a, b, c, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact16(LaserInf *list, const Vec *p, float a, float b, float c) {
    return list->support_530250(p, a, b, c, 5, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact13(LaserInf *list, const Vec *p, float a, float b, int count) {
    return list->support_530320(p, a, b, count, 0, 1);
}

static_assert(__builtin_offsetof(LaserDataInf,command)==0x98 && __builtin_offsetof(LaserDataInf,enabled_commands)==0x820 && __builtin_offsetof(LaserDataInf,arena)==0x880);
