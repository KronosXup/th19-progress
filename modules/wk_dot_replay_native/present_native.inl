namespace startup {
enum RS : unsigned {depth=7,shade=9,alpha_test=15,source=19,destination=20,cull=22,z_func=23,alpha_ref=24,alpha_func=25,blend=27,fog=28,fog_color=34,table_fog=35,fog_start=36,fog_end=37,fog_density=38,lights=137,vertex_fog=140,multisample=161,blend_op=171,separate_alpha=206,source_alpha=207,dest_alpha=208,alpha_op=209};
enum Stage : unsigned {color_op=1,color_arg1=2,color_arg2=3,alpha_operation=4,alpha_arg1=5,alpha_arg2=6,texcoord=11,tex_transform=24};
enum Sample : unsigned {address_u=1,address_v=2,address_w=3,mag=5,min_=6,mip=7};
inline void set(RS s,unsigned x){graphics.device->SetRenderState(s,x);}
inline void stage(Stage s,unsigned x){graphics.device->SetTextureStageState(0,s,x);}
inline void sample(Sample s,unsigned x){graphics.device->SetSamplerState(0,s,x);}
inline unsigned bits(float x) { return __builtin_bit_cast(unsigned,x); }
}
__declspec(dllexport) void f_4b47c0() {
 using namespace startup;
 set(depth,1);set(lights,0);set(cull,1);set(blend,1);set(separate_alpha,1);set(shade,2);
 set(source,5);set(destination,6);set(z_func,8);set(blend_op,1);set(source_alpha,2);set(dest_alpha,1);set(alpha_op,1);
 set(alpha_test,1);set(alpha_ref,1);set(alpha_func,7);set(fog,1);set(fog_density,bits(1.f));
 set(table_fog,0);set(vertex_fog,3);set(fog_color,0xffa0a0a0u);set(fog_start,bits(1000.f));set(fog_end,bits(5000.f));set(multisample,0);
 stage(alpha_operation,4);stage(alpha_arg1,2);stage(alpha_arg2,3);stage(color_op,4);stage(color_arg1,2);stage(color_arg2,3);stage(tex_transform,2);stage(texcoord,0);
 sample(mip,0);sample(mag,2);sample(min_,2);sample(address_w,3);sample(address_u,1);sample(address_v,1);
 if(auto* cache=animation){cache->state=11;cache->stage1=255;cache->stage2=255;cache->cached_bank=-1;cache->reserved_cache[0]=255;}
}

#include <direct.h>
#include <cstdarg>
#include <cstring>
#include "file_source.h"
#include "resource_log.h"
#include "lock_ops.h"
struct CaptureRect {int left,top,right,bottom;};
struct SnapInput {unsigned head[4],exposed;};
struct FrameSampler {unsigned header[6];double previous;unsigned fastStreak,frames;double cappedTotal,nominalTotal;float measured;};
struct FramePresenter {
    u8 beforePrefix[0x89];char prefix[0x20c8-0x89];
    double frameOpen;
    u8 middle[0x18];
    double previousPresent,submitTime;
    __declspec(dllexport) void capturePending();
    __declspec(dllexport) void f_4b5c70();
};
static_assert(__builtin_offsetof(FramePresenter,prefix)==0x89&&__builtin_offsetof(FramePresenter,frameOpen)==0x20c8&&__builtin_offsetof(FramePresenter,previousPresent)==0x20e8&&__builtin_offsetof(FramePresenter,submitTime)==0x20f0);
extern "C" {
extern SnapInput *captureInput; extern unsigned captureFlags;extern char captureDirectory[4096],restoreDirectory[4096];
extern const char snapshotFolder[],snapshotPattern[];
extern FrameSampler *frame_sampler;
extern u8 display_skip;
__declspec(dllimport) long __stdcall D3DXLoadSurfaceFromSurface(TextureLevel *,const void*,const CaptureRect *,TextureLevel *,const void*,const CaptureRect *,unsigned,unsigned);
__declspec(dllimport) void __stdcall Sleep(unsigned long);
int __cdecl resource_vformat(char*,unsigned,const char*,_locale_t,va_list);
__declspec(dllexport) int __cdecl format_snapshot(char *dst,unsigned count,const char *fmt,...);
__declspec(dllexport) int __fastcall path_exists(const char*);

}
static inline CaptureRect rectangle(const CaptureArea &a){return {a.x,a.y,a.x+a.w,a.y+a.h};}
int __cdecl format_snapshot(char *dst,unsigned count,const char *fmt,...){
    va_list ap;va_start(ap,fmt);int result=resource_vformat(dst,count,fmt,nullptr,ap);va_end(ap);return result;
}
int __fastcall path_exists(const char *name){
    std::lock_guard<Lock> lock(read_guard);
    wchar_t path[261]={};
    file_api::MultiByteToWideChar(932,0,name,-1,path,260);
    auto handle=file_api::CreateFileW(path,0x80000000,1,nullptr,3,0x08000080,nullptr);
    if(handle!=(void*)-1){file_api::CloseHandle(handle);return 1;}
    return 0;
}
void FramePresenter::capturePending(){
    auto *manager=animation;
    for(auto &job:manager->capture){
        if(job.bank<0)continue;
        if(manager->resources[job.bank]->targets[job.target].texture){
            manager->flush();
            TextureLevel *surface;
            if(manager->resources[job.bank]->targets[job.target].texture->GetSurfaceLevel(0,&surface)==0) {
                CaptureRect source=rectangle(job.source),dest=rectangle(job.destination);
                if(D3DXLoadSurfaceFromSurface(surface,nullptr,&dest,graphics.backBuffer,nullptr,&source,2,0)==0)
                    manager->resources[job.bank]->targets[job.target].texture->AddDirtyRect(nullptr);
                surface->Release();
            }
        }
        job.bank=-1;
    }
    if(!captureInput || !(captureInput->exposed&0x40000) || (captureFlags&0x800) || _chdir(captureDirectory))return;
    _mkdir(snapshotFolder);
    char file[256];
    for(int id=0;id<10000;++id){
        format_snapshot(file,256,snapshotPattern,prefix,id);
        if(!path_exists(file)){capture_screen(file);break;}
    }
    _chdir(restoreDirectory);
}
__declspec(dllexport) void f_535150(){
    if(graphics.offscreenPrimary){graphics.offscreenPrimary->Release();graphics.offscreenPrimary=nullptr;}
    if(graphics.offscreenAlternate){graphics.offscreenAlternate->Release();graphics.offscreenAlternate=nullptr;}
    if(graphics.backBuffer){graphics.backBuffer->Release();graphics.backBuffer=nullptr;}
    graphics.offscreenPrimary=nullptr;
}
__declspec(dllexport) void f_401ce0(){
    auto first=animation->resources.data();
    auto end=first+64;
    for(auto p=first;p!=end;++p){
        if(!*p)continue;
        for(int i=0;i<(*p)->texture_count;++i)
            if(((*p)->targets[i].flags&1) && (*p)->targets[i].texture){
                (*p)->targets[i].texture->Release();
                (*p)->targets[i].texture=nullptr;
            }
    }
}
__declspec(dllexport) void f_401c10(){
    auto first=animation->resources.data();
    auto end=first+64;
    for(auto p=first;p!=end;++p){
        if(!*p)continue;
        for(int i=0;i<(*p)->texture_count;++i)
            if((*p)->targets[i].flags&1)
                (*p)->targets[i].create((*p)->targets[i].info->width,(*p)->targets[i].info->height);
    }
}
static inline void start_display_object(Bank &bank,Object *o,int id){
    bank.support_403d90(o,id);
    o->related=nullptr;o->parent=nullptr;o->advance();
}
void GraphicsSystem::recoverTargets(){
    if(offscreenPrimary){cameras[3]=cameras[0];return;}
    if(!segmentBank)return;
    if(!backBuffer && device->GetBackBuffer(0,0,0,&backBuffer))return;
    segmentBank->targets[2].texture->GetSurfaceLevel(0,&offscreenPrimary);
    segmentBank->targets[3].texture->GetSurfaceLevel(0,&offscreenAlternate);
    if(!layers[0]->active){
        if(viewport_size.width==640){
            start_display_object(*segmentBank,layers[0],108);
            start_display_object(*segmentBank,layers[2],123);
            start_display_object(*segmentBank,layers[3],105);
            start_display_object(*segmentBank,layers[4],132);
            start_display_object(*segmentBank,layers[1],111);
            start_display_object(*segmentBank,layers[5],135);
            start_display_object(*segmentBank,layers[6],120);
            start_display_object(*segmentBank,layers[7],127);
        }else if(viewport_size.width==960){
            start_display_object(*segmentBank,layers[0],109);
            start_display_object(*segmentBank,layers[2],124);
            start_display_object(*segmentBank,layers[3],115);
            start_display_object(*segmentBank,layers[4],133);
            start_display_object(*segmentBank,layers[1],112);
            start_display_object(*segmentBank,layers[5],136);
            start_display_object(*segmentBank,layers[6],121);
            start_display_object(*segmentBank,layers[7],129);
        }else if(viewport_size.width==1280){
            start_display_object(*segmentBank,layers[0],110);
            start_display_object(*segmentBank,layers[2],125);
            start_display_object(*segmentBank,layers[3],116);
            start_display_object(*segmentBank,layers[4],134);
            start_display_object(*segmentBank,layers[1],113);
            start_display_object(*segmentBank,layers[5],137);
            start_display_object(*segmentBank,layers[6],122);
            start_display_object(*segmentBank,layers[7],131);
        }
    }
    if(magnification==1.5f)layers[3]->style_flags=0;
}
__declspec(dllexport) void advance_frame_statistics(){
    FrameSampler *s=frame_sampler;
    if(s){
        double now=FrameClock::f_4b5920();
        if(s->previous>now)s->previous=now;
        if(now-s->previous>=1.0){
            double dt=now-s->previous;
            s->previous+=dt;
            float fps=float(double(s->frames)/dt);
            s->measured=fps;
            if(fps>65.f)++s->fastStreak;
            else s->fastStreak=0;
            if(auto *game=pause_state){
                if(!(game->flags&0x14)){
                    s->nominalTotal+=60.;
                    if(fps>57.f)s->cappedTotal+=60.;
                    else s->cappedTotal+=fps;
                }
                game->flags&=~0x100u;
            }
            s->frames=0;
        }
        s->frames+=display_skip+1;
    }
    if(auto *card=reinterpret_cast<CardInf*>(drop_sides[0].status))card->settleTiming();
}
void FramePresenter::f_4b5c70(){
    frameOpen=FrameClock::f_4b5920();
    if(graphics.framerateMode==1 && frameOpen-previousPresent<1.0/60.0 && frameOpen-previousPresent>0.0){
        int pause=int((previousPresent+(1.0/60.0)-frameOpen)*1000.0-3.5);
        if(pause>0)Sleep(pause);
    }
    submitTime=FrameClock::f_4b5920();
    capturePending();
    if(graphics.device->Present(nullptr,nullptr,nullptr,nullptr)<0){
        f_535150();f_401ce0();
        graphics.device->Reset(&graphics.present);
        f_401c10();graphics.recoverTargets();f_4b47c0();graphics.recovery=2;
    }
    previousPresent=FrameClock::f_4b5920();
    advance_frame_statistics();
}
