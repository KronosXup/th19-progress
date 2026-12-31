#include "vars.h"
#include "rng.h"
#include "clock.inl"
#include "stream.inl"
#include "numeric.inl"
#include "operands.inl"
#include "reward.inl"
#include "notices.inl"
#include "distance.inl"
#include "ease.inl"
#include "channels.inl"
#include "bytecode.inl"
#include "effect.inl"
#include "attach.inl"
#include "spawn.inl"
#include "credits.inl"
#include "pending.inl"
#include "prepare_program.inl"
#include "tree.inl"
#include "life.inl"
#include "phase_steps.inl"

#include "object_signals.inl"

#include "beam.inl"

#include "drop.inl"

#include "pickup.inl"

#include "arena.inl"
#include "timers.h"
struct State413ab0 {
    Byte other[0x1c8];
    Timer age;
    Byte gap[0x310 - 0x1dc];
    int state;
    __declspec(dllexport) void support_413ab0(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State414760 {
    Byte other[0x18c];
    Timer age;
    Byte gap[0x1d8 - 0x1a0];
    int state;
    __declspec(dllexport) void support_414760(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State416830 {
    Byte other[0xec];
    Timer age;
    Byte gap[0x138 - 0x100];
    int state;
    __declspec(dllexport) void support_416830(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State431620 {
    Byte other[0x20];
    int state;
    Byte gap[0x614 - 0x24];
    Timer age;
    __declspec(dllexport) void support_431620(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct Countdown {
    Byte other[0x10];
    Timer age, secondary;
    Byte gap[0x10c - 0x38];
    int counter;
    Byte more[0x1f4 - 0x110];
    int current, previous, phase;
    __declspec(dllexport) void support_416bd0(int next) {
        phase = next;
        assign_time(age, 0);
    }
    __declspec(dllexport) void support_416ca0(int next) {
        previous = current;
        current = next;
        phase = 0;
        assign_time(age, 0);
        assign_time(secondary, 0);
        counter = 0;
    }
};
static_assert(sizeof(Countdown) == 0x200);
struct TimingPair {
    Byte other[0x28];
    Timer first, second;
    __declspec(dllexport) void support_40ec10() { assign_time(first, 0); }
    __declspec(dllexport) void support_40ecf0() { assign_time(second, 0); }
};
struct Change {
    Byte other[0x2c];
    int previous, current, step;
    __forceinline void change(int next) {
        previous = current;
        current = next;
        step = 0;
    }
};
struct State40a770 : Change {
    int extra;
    Timer age;
    __declspec(dllexport) void support_40a770(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct State431b60 : Change {
    Timer age;
    __declspec(dllexport) void support_431b60(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct TimedPosition {
    Byte ignored[0x88];
    Timer age;
    Vec3 position;
    __forceinline int start(const Vec3 *at) {
        assign_time(age, 0);
        position = *at;
        return 0;
    }
};
struct Spawn417b10 : TimedPosition {
    __declspec(dllexport) int support_417b10(const Vec3 *at) { return start(at); }
};
struct Spawn53b110 : TimedPosition {
    __declspec(dllexport) int support_53b110(const Vec3 *at) { return start(at); }
};
struct Spawn420300 : TimedPosition {
    Byte other[0x10c - 0xa8];
    int duration;
    __declspec(dllexport) int support_420300(const Vec3 *at) {
        start(at);
        duration = 10;
        return 0;
    }
};
struct FrameOrigin {
    Byte other[0x12800];
    Timer age;
    __declspec(dllexport) void support_430050(int when) { assign_time(age, when); }
};

struct Record {
    Word a, b, c, d, e, f, g, h, i, j, k, l, m, n, o;
    __declspec(dllexport) Record *support_40e5d0() {
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        l = 0;
        m = 0;
        n = 0;
        o = 0;
        return this;
    }
};
struct LinkRecord {
    Word a, b, c, d, e;
    Word f, g, h, i, j, k;
    BindingLink node;
    __declspec(dllexport) LinkRecord *support_415d20() {
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        node.item = nullptr;
        node.next = nullptr;
        node.prev = nullptr;
        node.owner = nullptr;
        return this;
    }
};

#include "motion.inl"

#include "clock_family.inl"
struct TwoClocks {
    Word other;
    Timer age;
    Byte a[0x88 - 0x18];
    Timer wait;
    Byte b[0xc0 - 0x9c];
    int mode;
    Byte c[8];
    Identity binding;
    __declspec(dllexport) int support_417650(int side) {
        assign_time(age, 0);
        binding.attach(side);
        assign_time(wait, -1);
        mode = -1;
        return 0;
    }
};
using Cubic = VectorLine;
struct Settings {
    Vec from, to, tangent_a, tangent_b;
    Word unused[3];
    int side;
    Word mode_flags, variant, mark, override_tangents, other;
};
struct Configured {
    Word other;
    Settings parameters;
    Timer age;
    int duration;
    Motion start_pos;
    Cubic path;
    Vec end_pos, original;
    BindingLink node;
    Handle main_effect;
    Object overlay;
    Word extra;
    Identity binding;
    __declspec(dllexport) __declspec(noinline) int support_417710(const Settings *input) {
        parameters = *input;
        assign_time(age, 0);
        node.init(this);
        binding.attach(parameters.side);
        return 0;
    }
};
static_assert(sizeof(Configured) == 0x77c);
struct SideOwner {
    Byte other[0x38];
    Identity binding;
    __declspec(dllexport) void support_4edaf0(int side) { binding.attach(side); }
};
struct FirstNode {
    Byte a[0x94];
    BindingLink node;
    Byte b[0x6e4 - 0xa4];
    Identity binding;
    __declspec(dllexport) int support_51c600(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct SecondNode {
    Byte a[0x50];
    BindingLink node;
    Byte b[0x70 - 0x60];
    Identity binding;
    __declspec(dllexport) int support_51ce00(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct PlayerBinding {
    Byte other[0x11c];
    int index;
    Byte *state;
    Side *context;
    __forceinline void init(int side) {
        index = side;
        context = &drop_sides[side];
        state = context->player + 0x22f8;
    }
};
struct FirstBinding : PlayerBinding {
    __declspec(dllexport) void support_54f2c0(int side) { init(side); }
};
struct SecondBinding : PlayerBinding {
    __declspec(dllexport) void support_54f300(int side) { init(side); }
};
struct Phases {
    Timer a, b, c;
    Word first, other, second;
    Byte more[0x64 - 0x48];
    Identity binding;
    __declspec(dllexport) void support_545a90(int side) {
        assign_time(a, 0);
        second = 0;
        first = 0;
        assign_time(c, 0);
        assign_time(b, 0);
        binding.attach(side);
    }
};

#include "factories.inl"

#include "activate.inl"

#include "arcs.inl"

unsigned short Rng::support_401960() {
    u32 out;
    {
        ScopedLock lock(stream_guard);
        out = last = advance();
    }
    return static_cast<unsigned short>(out);
}

#include "transits.inl"

extern "C" __declspec(dllexport) float symm(Rng *p) { return p->unit(); }
#include "embedded.inl"

#include "bearings.inl"

#include "attack.inl"
#include "deployment.inl"
#include "issuance.inl"

#include "alternate.inl"
#include "markers.inl"
#include "lineup.inl"

#include "chunk_graphics.inl"
#include "chunk_asset.inl"
#include "resource_pump.inl"

#include "texture_reader.inl"

struct DrawJob {u32 unused,flags;};
struct PrimitiveRef {short tag,stride,script,slot;PrimitiveRef* next(){return reinterpret_cast<PrimitiveRef*>(reinterpret_cast<char*>(this)+stride);}};
struct MeshBlock {short id;u8 metadata,flags;u8 placement[24];PrimitiveRef first;};
struct StageInfo {short meshes,objects;};
#include "scene_motion.h"
class TaskInf {public:
 virtual ~TaskInf(){} virtual void activateTasks(){if(before)before->flags|=2u;if(after)after->flags|=2u;}
 __declspec(dllexport) virtual void deactivateTasks(){if(before) before->flags&=~2u;if(after)after->flags&=~2u;}
 u32 taskState;DrawJob* before,*after;};
 class BackGroundInf:public TaskInf {public:SceneMotion motion;u8 to_handles[0x3588-0x10-sizeof(SceneMotion)];Handle canvasFront,canvasBack;u8 to_tint[0x35e4-0x3590];unsigned tint;
 Object* objects;StageInfo* header;MeshBlock** meshes;u8 reserved[8];Bank* bank;u8 counters[12];unsigned flags;Clock transition;u32 aux,frame;void *cachedScene;unsigned cachedBytes;DrawJob* finalJob;~BackGroundInf() override;
 __declspec(dllexport) int f_4ebe70();__declspec(dllexport) int advance_frame();__declspec(dllexport) void activateTasks() override;};
static_assert(sizeof(PrimitiveRef)==8 && __builtin_offsetof(MeshBlock,first)==28 && __builtin_offsetof(BackGroundInf,bank)==0x35fc && __builtin_offsetof(BackGroundInf,finalJob)==0x3634);
int BackGroundInf::f_4ebe70(){
 for(int i=0;i<header->meshes;++i){MeshBlock& mesh=*meshes[i];if(!(mesh.flags&1))continue;int live=0;
  for(auto*p=&mesh.first;p->tag>=0;p=p->next()){auto& sprite=objects[p->slot];sprite.advance();if(sprite.position>=0)++live;}
  if(!live)mesh.flags&=~1;}
 return 0;}
void BackGroundInf::activateTasks(){
 before->flags|=2;after->flags|=2;finalJob->flags|=2;int slot=0;
 for(int i=0;i<header->meshes;++i){meshes[i]->flags=1;
  for(auto*p=&meshes[i]->first;p->tag>=0;p=p->next()){Object* o=&objects[slot];bank->install(o,p->script);p->slot=static_cast<short>(slot);++slot;}}
 motion.cursor=0;}

#include <bit>
static inline float magnitude(float x){return std::bit_cast<float>(std::bit_cast<unsigned>(x)&0x7fffffffu);}
static_assert(__builtin_offsetof(BackGroundInf,motion)+__builtin_offsetof(SceneMotion,layers)==0x3c4 && __builtin_offsetof(BackGroundInf,frame)==0x3628);
extern "C" double __cdecl runtime_sqrt(double);
int BackGroundInf::advance_frame() {
 if((flags&8)||((flags&4)&&transition.current>=60))return 1;
 View &v=motion.stageCamera;
 v.jitter[0]={0,0,0};v.jitter[1]={0,0,0};v.jitter[2]={0,0,0};
 Vec normal=v.target+v.targetShift;
 float length=float(runtime_sqrt(double(normal.x*normal.x+normal.y*normal.y+normal.z*normal.z)));
 if(!(magnitude(length)<.01f)){normal.x/=length;normal.y/=length;normal.z/=length;}
 v.direction=normal;tint=0x808080;
 if(!(flags&4)||transition.current<30){f_4ebe70();motion.stepScript();}
 view=v;
 for(Object& o:motion.layers)o.advance();
 motion.stepTracks();
 ++frame;
 return 1;
}

class AsciiInf : public TaskInf {
 public: char display[0x197c4-sizeof(TaskInf)];DrawJob* overlays[4];__declspec(dllexport) void activateTasks() override;};
void AsciiInf::activateTasks(){before->flags|=2;after->flags|=2;overlays[0]->flags|=2;overlays[1]->flags|=2;overlays[2]->flags|=2;overlays[3]->flags|=2;}
extern "C" __declspec(dllexport) void processTaskState(TaskInf*task,bool active) {if(active)task->activateTasks();else task->deactivateTasks();}
#include <new>
extern "C" __declspec(dllexport) TaskInf* createAsciiIn(void *p){return ::new(p)AsciiInf;}

extern "C" void __cdecl stageBankUnload(Manager*,int);
struct StageQueue {int detach(DrawJob*);};
extern "C" {extern StageQueue *sceneScheduler;extern unsigned flagsDuringShutdown;extern BackGroundInf *sceneForeground,*sceneLoading;}
void Manager::closeStageBank(int idx){stageBankUnload(this,idx);}
static void dropStageStorage(void*p){if(p){StreamLock lock(allocation_guard);if(!lock.acquired())raise_error(5);release(p);}}
static void clearStageSprite(Object& o){dropStageStorage(o.buffer);o.buffer=nullptr;o.size=0;o.handle.v=0;o.position=-1;if(o.deferred){for(;;){}}}
SceneMotion::~SceneMotion(){for(unsigned i=8;i--;)clearStageSprite(layers[i]);}
static void removeStageTask(DrawJob*t){if(t){auto*q=sceneScheduler;StreamLock lock(chain_lock);if(!lock.acquired())raise_error(5);q->detach(t);}}
BackGroundInf::~BackGroundInf(){
 removeStageTask(before);removeStageTask(after);removeStageTask(finalJob);
 if(objects){for(int i=0;i<header->objects;i++)clearStageSprite(objects[i]);dropStageStorage(objects);objects=nullptr;}
 for(auto& obj:motion.layers)clearStageSprite(obj);
 if(header){dropStageStorage(header);header=nullptr;}
 dropStageStorage(cachedScene);cachedScene=nullptr;
 if(canvasFront.v){canvasFront.dispose();canvasFront.v=0;}if(canvasBack.v){canvasBack.dispose();canvasBack.v=0;}
 if(!(flagsDuringShutdown&1))animation->closeStageBank(3+(aux&1));
 if(sceneForeground==this)sceneForeground=nullptr;if(sceneLoading==this)sceneLoading=nullptr;
}
extern "C" __declspec(dllexport) void disposeStageTask(TaskInf*task){delete task;}
