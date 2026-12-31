#include "graphics.h"
// The sharing origin for Graphics::device is the address returned by D3D9::CreateDevice.
// Reconstructed acquisition portion (4B4EA0..4B4F32), not the full graphics setup.
__declspec(dllexport) bool acquire_tile_device(void* window, PresentParameters* params, bool software_only){
    if(!software_only){
        if(graphics.factory->CreateDevice(0,1,window,0x40,params,&graphics.device)==0)return true;
        if(graphics.factory->CreateDevice(0,1,window,0x20,params,&graphics.device)==0)return true;
    }
    if(graphics.factory->CreateDevice(0,2,window,0x20,params,&graphics.device)==0)return true;
    if(graphics.device){graphics.device->Release();graphics.device=nullptr;}
    return false;
}

#include "tiles.inl"
#include "tile_lifetime.inl"
// D3D9 render, texture and sampler states selected by the renderer at startup.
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

__declspec(dllexport) void __stdcall f_533660(int x,int y){
    auto &v=graphics.regions;
    v.x=x;v.y=y; v.main=v.active; v.main.x=x;v.main.y=y;v.main.width=window_size.width;v.main.height=window_size.height;
    v.left.x=x-int(window_scale*-16.f);v.left.y=y-int(window_scale*-16.f);
    v.left.width=int(window_scale*296.f);v.left.height=int(window_scale*448.f);
    v.right.x=x-int(window_scale*-328.f);v.right.y=y-int(window_scale*-16.f);
    v.right.width=int(window_scale*296.f);v.right.height=int(window_scale*448.f);
}

static inline void release_surface(DisplaySurface *&surface) {
    if(surface){surface->Release();surface=nullptr;}
 }
 __declspec(dllexport) void f_535150(){
    release_surface(graphics.offscreenPrimary);
    release_surface(graphics.offscreenAlternate);
    release_surface(graphics.backBuffer);
    graphics.offscreenPrimary=nullptr;
 }
 
__declspec(dllexport) void f_401ce0(){
    auto first=animation->banks;
    auto end=first+64;
    for(auto p=first;p!=end;++p) {
        if(!*p)continue;
        for(int i=0;i<(*p)->count;++i){
            if(((*p)->targets[i].flags&1) && (*p)->targets[i].texture){
                (*p)->targets[i].texture->Release();
                (*p)->targets[i].texture=nullptr;
            }
        }
    }
}
