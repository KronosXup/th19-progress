#include <bit>
struct StageInstruction {
 int frame;short operation,bytes;
 const int* words()const{return reinterpret_cast<const int*>(this+1);}
 float scalar(int k)const{return std::bit_cast<float>(words()[k]);}
 Vec vector(int k)const{return {scalar(k),scalar(k+1),scalar(k+2)};}
};
struct BackGroundInf;
struct StageGrid {int rows,columns;Handle center;Handle*handles;void*indices,*vertices,*scratch;int config,side;StageGrid(int,int,int,int);__declspec(dllexport) void pack_strips();void set_texture_bounds(float,float,float,float);void set_position_bounds(float,float,float,float); ~StageGrid();};
template<class T> static inline void releaseStageArray(T*&p){if(p){acquire(allocation_guard);release(p);leave(&allocation_guard);p=nullptr;}}
StageGrid::~StageGrid(){
 center.dispose();releaseStageArray(vertices);releaseStageArray(scratch);
 for(int j=0;j<rows-1;++j)handles[j].dispose();
 releaseStageArray(handles);releaseStageArray(indices);
}
struct StageGridOwner {__declspec(dllexport) static void __stdcall release_grid(StageGrid**p){if(*p){(*p)->~StageGrid();acquire(allocation_guard);::operator delete(*p);leave(&allocation_guard);}}};
void Object::reset_payload(){if(buffer){void*p=buffer;acquire(allocation_guard);release(p);leave(&allocation_guard);}buffer=nullptr;size=0;handle.v=0;position=-1;if(deferred)for(;;){}}
static_assert(__builtin_offsetof(Object,deferred)==0x55c && __builtin_offsetof(StageGrid,center)==8);

extern "C" {void __cdecl resetStageSprite(Object*);void __stdcall clearMesh(StageGrid**);}
static_assert(__builtin_offsetof(Manager,pool)==0x710 && sizeof(StageGrid)==0x24);

template<class T>struct StageBase:Tween<T>{};
template<>struct StageBase<StageFog>:Tween<StageFog>{    __declspec(dllexport) StageFog f_40bed0() {
        if(frames>0){time++;if(time.current>=frames){start(time,frames);frames=0;if(method==7 || method==17) return first;return last;}}else if(frames==0){if(method==7 || method==17) return first;return last;}
        if (method == 7) {
            auto previous=first;previous += last;first=previous;
            current = first;
        } else if (method == 17) {
            const auto previous = first;
            first = previous.add_fog(b);
            b = b.add_fog(last);
            current = first;
        } else if (method == 8) {
            float t = time.fraction / float(frames);
const float h00 = (t - 1.f) * (t - 1.f) * (2.f * t + 1.f);
const float h01 = (3.f - t * 2.f) * (t * t);
const float h10 = (1.f - t) * (1.f - t) * t;
const float h11 = (t - 1.f) * t * t;
current=first.scale_fog(h00).add_fog(last.scale_fog(h01)).add_fog(a.scale_fog(h10)).add_fog(b.scale_fog(h11));
        } else {
            float u = support_4d5e10(method, time.fraction, float(frames));
            current = (last-first).scale_fog(u).add_fog(first);
        }
        return current;
    }};
template<>struct StageBase<Vec>:VectorLine{};
template<>struct StageBase<float>:FloatLine{};
template<class T> struct StageTrack:StageBase<T> {
 void start(int f,int ease,T from,T to){this->frames=f;this->method=ease;this->first=from;this->last=to;this->time.assign(0);}
 void hermite(int f,T from,T va,T to,T vb){this->frames=f;this->method=8;this->first=from;this->a=va;this->last=to;this->b=vb;this->time.assign(0);}
 __declspec(noinline) T sample(){return this->next();}
};
static StageFog fogAt(const StageInstruction&i,int k){unsigned c=i.words()[k];return StageFog(i.scalar(k+1),i.scalar(k+2),float(c&255),float(c>>8&255),float(c>>16&255),float(c>>24));}
extern "C" unsigned scriptClearColor;
struct StageProgram {
 Clock clock;int cursor;unsigned char shakeType;unsigned char padding[3];Clock shakeTimer,shakePhase;
 StageTrack<Vec> lookTrack,eyeTrack,upTrack;StageTrack<StageFog> fogTrack;StageTrack<float> distanceTrack;
 View localCamera;BackGroundInf*owner;Object sprites[8];int layer[8];float stateTail[1];StageGrid*meshes[2];float intensity[2],spread[2];int meshState[2];Clock meshTime[2];float a[2],b[2];int meshMode;unsigned tint; // distance limit at 0x3574
 __declspec(dllexport) void start_fog(int duration,int easing,const StageFog& target);__declspec(dllexport) void advance_tracks(); __declspec(dllexport) int advance_script();
};
static_assert(__builtin_offsetof(StageProgram,localCamera)==0x224 && __builtin_offsetof(StageProgram,owner)==0x3b0 && __builtin_offsetof(StageProgram,layer)==0x3554 && __builtin_offsetof(StageProgram,stateTail)==0x3574);
static_assert(__builtin_offsetof(StageProgram,meshes)==0x3578 && __builtin_offsetof(StageProgram,meshTime)==0x3598 && __builtin_offsetof(StageProgram,meshMode)==0x35d0);

