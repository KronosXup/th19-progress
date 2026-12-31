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

struct BackGroundInf;struct DrawJob {u32 unused,flags;u8 to_owner[0x24-8];BackGroundInf *receiver;};
struct PrimitiveRef {short tag,stride,script,slot;PrimitiveRef* next(){return reinterpret_cast<PrimitiveRef*>(reinterpret_cast<char*>(this)+stride);}};
struct MeshBlock {short id;u8 metadata,flags;u8 placement[24];PrimitiveRef first;};
struct StageInfo {short meshes,objects;unsigned places,commands,unused;char bankName[128];};
struct TaskInf {virtual ~TaskInf(){}virtual void activateTasks(){if(before)before->flags|=2u;if(after)after->flags|=2u;}virtual void disableTasks(){if(before)before->flags&=~2u;if(after)after->flags&=~2u;}unsigned state;DrawJob*before,*after;TaskInf():state(2),before(nullptr),after(nullptr){}};
#include "stage_types.inl"
struct BackGroundInf;struct ScenePayload;extern "C" {void __cdecl constructScenePayload(ScenePayload*);void __cdecl destroyStagePayload(BackGroundInf*);void __stdcall discardStage(BackGroundInf*);}
struct ScenePayload:StageProgram {ScenePayload();};static_assert(sizeof(ScenePayload)==0x35d8);
struct BackGroundInf : TaskInf {BackGroundInf();~BackGroundInf()override;void activateTasks()override;ScenePayload stage;Object* objects;StageInfo* header;MeshBlock** meshes;u8 *placement,*script;Bank* bank;int values[3];union{unsigned flags;struct{unsigned lifecycle:4,other:28;};};Clock transition;int stageNumber,frame;u8 *cachedScene;unsigned cachedBytes;DrawJob* finalJob;
 __declspec(dllexport) int load_stage_archive(const char*);__declspec(dllexport) int advance_frame();__declspec(dllexport) int open_stage(const char*);__declspec(dllexport) int initialize_background(const char*,int);__declspec(dllexport) int advance_mesh_sprites();__declspec(dllexport) void load_mesh_sprites();};
static_assert(sizeof(PrimitiveRef)==8 && __builtin_offsetof(MeshBlock,first)==28 && __builtin_offsetof(BackGroundInf,bank)==0x35fc && __builtin_offsetof(BackGroundInf,finalJob)==0x3634);
int BackGroundInf::advance_mesh_sprites(){
 for(int i=0;i<header->meshes;++i){MeshBlock& mesh=*meshes[i];if(!(mesh.flags&1))continue;int live=0;
  for(auto*p=&mesh.first;p->tag>=0;p=p->next()){auto& sprite=objects[p->slot];sprite.advance();if(sprite.position>=0)++live;}
  if(!live)mesh.flags&=~1;}
 return 0;}
void BackGroundInf::load_mesh_sprites(){
 before->flags|=2;after->flags|=2;finalJob->flags|=2;int slot=0;
 for(int i=0;i<header->meshes;++i){meshes[i]->flags=1;
  for(auto*p=&meshes[i]->first;p->tag>=0;p=p->next()){Object* o=&objects[slot];bank->install(o,p->script);p->slot=static_cast<short>(slot);++slot;}}
 stage.cursor=0;}

extern "C" {
extern char stage_path[260];extern const char stage_missing[],stage_empty[],bank_ready[],bank_already[];
extern unsigned char stage_io_flags;
extern void (__stdcall *stageWait)(unsigned);
int __cdecl stage_copy(char*,unsigned,const char*);int __cdecl stage_append(char*,unsigned,const char*);
void *__cdecl stage_memcpy(void *,const void *,unsigned);void __cdecl stage_trace(const char*,...);void __cdecl stageNotice(int*,const char*,...);
}
__declspec(dllexport) Bank *__stdcall load_stage_bank(unsigned slot,const char *name){
 if(animation->resources[slot]){stage_trace(bank_already,name);return animation->resources[slot];}
 Bank *b=animation->open_bank(slot,name);if(!b)return nullptr;auto wait=stageWait;b->blocked=1;
 do{if(stage_io_flags&0x60)break;wait(1);}while(b->blocked);
 stage_trace(bank_ready,name);return b;
}
int BackGroundInf::load_stage_archive(const char *name){
 if(!cachedScene){
  stage_copy(stage_path,sizeof stage_path,stage_empty);stage_append(stage_path,sizeof stage_path,name);
  cachedScene=Store::read(stage_path,&cachedBytes,0);if(!cachedScene)return -1;
 }
 header=static_cast<StageInfo*>(support_4d7440(cachedBytes,0));
 stage_memcpy(header,cachedScene,cachedBytes);
 bank=load_stage_bank(3+(stageNumber&1),header->bankName);
 if(!bank){stageNotice(&resource_log,stage_missing);return -1;}
 auto *start=reinterpret_cast<u8*>(header);
 meshes=reinterpret_cast<MeshBlock**>(start+0x90);placement=start+header->places;script=start+header->commands;
 for(int i=0;i<header->meshes;i++)meshes[i]=reinterpret_cast<MeshBlock*>(reinterpret_cast<unsigned>(meshes[i])+reinterpret_cast<unsigned>(header));
 objects=static_cast<Object*>(allocate(sizeof(Object)*header->objects));clear_bytes(objects,0,sizeof(Object)*header->objects);return 0;
}
int BackGroundInf::open_stage(const char *name){return load_stage_archive(name)?-1:0;}

static_assert(sizeof(BackGroundInf)==0x3638 && __builtin_offsetof(BackGroundInf,stage)+__builtin_offsetof(ScenePayload,owner)==0x3c0);
#include <algorithm>
using StageHandler=int(__cdecl*)(BackGroundInf*);
extern "C" {extern BackGroundInf *activeStage;extern int requestedStage;extern const char badStageData[];
 DrawJob *__stdcall createStageTask(StageHandler);int __stdcall insertStageUpdate(DrawJob*,int);int __stdcall insertStageDraw(DrawJob*,int);
 void __cdecl stageError(int*,const char*);int __cdecl stageUpdate(BackGroundInf*);int __cdecl stageFirstDraw(BackGroundInf*);int __cdecl stageSecondDraw(BackGroundInf*);}
int BackGroundInf::initialize_background(const char *name,int reserved){
 activeStage=this;stageNumber=requestedStage=std::clamp(requestedStage,0,999);
 if(load_stage_archive(name)){report_resource_failure(&resource_log,badStageData);return -1;}
 stage.owner=this;stage.localCamera=view;
 stage.localCamera.origin={0.f,0.f,-600.f};stage.localCamera.target={0.f,300.f,600.f};stage.localCamera.up={0.f,1.f,0.f};stage.localCamera.offset={0.f,0.f,0.f};stage.localCamera.targetShift={0.f,0.f,0.f};
 float distance=3100.f;stage.stateTail[0]=distance*distance;
 auto *update=createStageTask(stageUpdate);update->flags&=~2u;update->receiver=this;insertStageUpdate(update,22);before=update;
 auto *draw=createStageTask(stageFirstDraw);draw->flags&=~2u;draw->receiver=this;insertStageDraw(draw,3);after=draw;
 auto *overlay=createStageTask(stageSecondDraw);overlay->flags&=~2u;overlay->receiver=this;insertStageDraw(overlay,6);finalJob=overlay;
 frame=0;stage.clock.assign(0);flags|=1;stage.lookTrack.frames=0;stage.eyeTrack.frames=0;return 0;
}

ScenePayload::ScenePayload(){constructScenePayload(this);}
BackGroundInf::BackGroundInf(){
 lifecycle=0;transition.previous=0;transition.current=0;transition.fraction=0;transition.slot=0;
 objects=nullptr;header=nullptr;meshes=nullptr;placement=nullptr;script=nullptr;bank=nullptr;
 for(auto&v:values)v=0;transition.flags=0;stageNumber=0;frame=0;cachedScene=nullptr;cachedBytes=0;finalJob=nullptr;
}
BackGroundInf::~BackGroundInf(){destroyStagePayload(this);}
void BackGroundInf::activateTasks(){load_mesh_sprites();}
struct StageFactory {
 __declspec(dllexport) static BackGroundInf* __fastcall create_background(const char*name){
  debug_memory_resource memory;std::pmr::polymorphic_allocator<BackGroundInf> alloc(&memory);
  auto* stage=alloc.new_object<BackGroundInf>();
  if(stage&&stage->initialize_background(name,0)==0)return stage;
  if(stage)discardStage(stage);return nullptr;
 }
};



static_assert(__builtin_offsetof(BackGroundInf,script)==0x35f8);
#include "stage_script_camera.inl"
extern "C" double __cdecl runtime_sqrt(double); extern "C" void __cdecl traceStageTracks(StageProgram*);
#include "stage_warp.inl"


int BackGroundInf::advance_frame(){
 if((flags&8)||((flags&4)&&transition.current>=60))return 1;
 View &v=stage.localCamera;
 v.jitter[0]={0,0,0};v.jitter[1]={0,0,0};v.jitter[2]={0,0,0};
 Vec normal=v.target+v.targetShift;
 float length=float(runtime_sqrt(double(normal.x*normal.x+normal.y*normal.y+normal.z*normal.z)));
 if(!(std::bit_cast<float>(std::bit_cast<unsigned>(length)&0x7fffffffu)<.01f)){normal.x/=length;normal.y/=length;normal.z/=length;}
 v.direction=normal;stage.tint=0x808080;
 if(!(flags&4)||transition.current<30){advance_mesh_sprites();stage.advance_script();}
 view=v;
 for(Object& o:stage.sprites)o.advance();
 stage.advance_tracks();
 ++frame;
 return 1;
}
