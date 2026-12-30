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
