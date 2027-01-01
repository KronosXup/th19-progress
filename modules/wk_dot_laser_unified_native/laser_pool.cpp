#include "beam_laser.h"
#include <array>
#include "area_platform.h"
#include "curve_laser.h"
#include "laser_manager.h"
#include "laser_families.h"
#include "arena.h"
#include <memory_resource>
#include <new>
template<class T, unsigned Alignment=alignof(T)> struct LaserObjectAllocator {
    std::pmr::memory_resource *resource;
    struct ConstructionGuard {
        std::pmr::memory_resource *resource;
        T *object;
        ~ConstructionGuard() { if(resource)resource->deallocate(object,sizeof(T),Alignment); }
    };
    void *allocate_bytes(unsigned bytes,unsigned alignment) {
        return resource->allocate(bytes,alignment);
    }
    T *allocate(unsigned count) {
        void *const storage=allocate_bytes(std::_Get_size_of_n<sizeof(T)>(count),Alignment);
        return static_cast<T*>(storage);
    }
    void construct(T *object);
    T *create() {
        T *const object=allocate(1);
        ConstructionGuard guard{resource,object};
        construct(object);
        guard.resource=nullptr;
        return object;
    }
};
template<class T,unsigned Alignment> void LaserObjectAllocator<T,Alignment>::construct(T *object) {
    clear_bytes(object,0,sizeof(T));
    ::new(object) T;
}
// The manager's constructor initializes its own task and queue state.
// Use the ordinary uses-allocator forwarding contract for that object.
template<> inline void LaserObjectAllocator<LaserInf,4>::construct(LaserInf *object) {
    std::apply([object](auto&&... args) {
        return ::new(static_cast<void*>(object)) LaserInf(std::forward<decltype(args)>(args)...);
    },std::uses_allocator_construction_args<LaserInf>(*this));
}
LaserInf *LaserPool::allocate_manager(const char *) {
    debug_memory_resource resource{};
    LaserObjectAllocator<LaserInf> pool{&resource};
    return pool.create();
}
Laser *LaserPool::infinite(const char *) {
    debug_memory_resource resource{};
    LaserObjectAllocator<LaserInfiniteInf,8> pool{&resource};
    return pool.create();
}
Laser *LaserPool::beam(const char *) {
    debug_memory_resource resource{};
    LaserObjectAllocator<LaserBeamInf,8> pool{&resource};
    return pool.create();
}
Laser *LaserPool::curve(const char *) {
    debug_memory_resource resource{};
    LaserObjectAllocator<LaserCurveInf,8> pool{&resource};
    return pool.create();
}
extern "C" Laser *__stdcall field_new_line(LaserInf *) {
    debug_memory_resource resource;
    void *storage=resource.do_allocate(sizeof(LaserLineInf),8);
    clear_bytes(storage,0,sizeof(LaserLineInf));
    return ::new(storage) LaserLineInf;
}
