
extern "C" {
extern int segments_enabled, display_width;
}
struct RenderMeshInf {
    int count, points;
    Handle first;
    Handle *next;
    Object **objects;
    SamplePoint *vertices;
    Vec *positions;
    int side;
    DropSide *source;

    __declspec(dllexport) void f_505940();
    __declspec(dllexport) RenderMeshInf(int rows, int length, int custom, int player);
};
static_assert(sizeof(RenderMeshInf)==36 && sizeof(DropSide)==60);
RenderMeshInf::RenderMeshInf(int rows, int length, int custom, int player) {
    count = 0;
    points = 0;
    first.v = 0;
    next = nullptr;
    objects = nullptr;
    vertices = nullptr;
    positions = nullptr;
    side = 0;
    source = nullptr;
    if (!segments_enabled)
        return;
    side = player;
    source = &drop_sides[player];
    count = rows;
    points = length;
    next = static_cast<Handle *>(storage->reserve_bytes(sizeof(Handle)*rows - 1, __FILE__));
    objects = static_cast<Object **>(storage->reserve_bytes(sizeof(Object *)*rows - 1, __FILE__));
    vertices = static_cast<SamplePoint *>(storage->reserve_bytes(sizeof(SamplePoint)*rows*length, __FILE__));
    positions = static_cast<Vec *>(storage->reserve_bytes(sizeof(Vec)*rows*length, __FILE__));
    if (!custom) {
        Handle token; first = *start_fixed_strip(&token,2, 105);
        auto *head = animation->find_now(first);
        if (!head)
            first.v = 0;
        head->prepare = 4;
        head->owner_data = this;
        head->hide_now();
        for (int k=0; k<count-1; ++k) {
            Handle child; next[k] = *start_fixed_strip(&child,length, 105);
            auto *obj = animation->lookup(next[k]);
            if (!obj)
                next[k].v = 0;
            objects[k] = obj;
            objects[k]->mode = 0;
            objects[k]->viewport = 0;
        }
    } else {
        int script = display_width==640 ? 127 : display_width==960 ? 129 : 131;
        Handle token; first = *start_script_strip(&token,2, script);
        auto *head = animation->find_now(first);
        if (!head)
            first.v = 0;
        head->prepare = 4;
        head->owner_data = this;
        head->hide_now();
        for (int k=0; k<count-1; ++k) {
            Handle child; next[k] = *start_script_strip(&child,length, script);
            auto *obj = animation->lookup(next[k]);
            if (!obj)
                next[k].v = 0;
            objects[k] = obj;
            objects[k]->mode = 0;
            objects[k]->viewport = 0;
        }
    }
    return;
}
void RenderMeshInf::f_505940() {
    if (count) {
        const SamplePoint *src=vertices;
        for (int row=0;row<count-1;++row) {
            auto *dst=static_cast<SamplePoint*>(objects[row]->buffer);
            for(int col=0;col<points;++col) {
                *dst++=*src;
                *dst++=src[points];
                ++src;
            }
        }
    }
}

__declspec(dllexport) int __cdecl f_506920(Object *sprite) { static_cast<RenderMeshInf*>(sprite->owner_data)->f_505940(); return 0; }
#include <memory_resource>
class debug_memory_resource final : public std::pmr::memory_resource {
 public:
 ~debug_memory_resource() override {}
 void* do_allocate(unsigned n,unsigned) override {StreamLock guard(allocation_guard);if(!guard.acquired())raise_error(5);return ::operator new(n);}
 void do_deallocate(void*p,unsigned,unsigned) override {StreamLock guard(allocation_guard);if(!guard.acquired())raise_error(5);::operator delete(p);}
 bool do_is_equal(const std::pmr::memory_resource&)const noexcept override{return true;}
};
RenderMeshInf* Storage::create_mesh(const char*site,int rows,int points,int mode,int side){
 debug_memory_resource mem;
 std::pmr::polymorphic_allocator<RenderMeshInf> a(&mem);
 return a.new_object<RenderMeshInf>(rows,points,mode,side);
}

struct MeshAttachment{
 char prefix[0x55cc];RenderMeshInf *mesh;unsigned reserved;float magnitude;char to_side[0x5638-0x55d8];int side;
 __declspec(dllexport) void initialize_if_visible(){if(magnitude>0.f)mesh=storage->create_mesh(__FILE__,17,17,0,side);}
};
static_assert(__builtin_offsetof(MeshAttachment,magnitude)==0x55d4 && __builtin_offsetof(MeshAttachment,side)==0x5638);
