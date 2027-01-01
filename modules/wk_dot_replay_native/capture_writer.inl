extern "C" Lock capture_guard;
#include "file_source.h"
#include "lock_ops.h"
#include <cstring>
#include <cstdlib>
namespace file_api {
extern "C" {
__declspec(dllimport) int __stdcall WriteFile(void*,const void*,unsigned long,unsigned long*,void*);
__declspec(dllimport) unsigned long __stdcall GetLastError();
__declspec(dllimport) unsigned long __stdcall FormatMessageW(unsigned long,const void*,unsigned long,unsigned long,wchar_t*,unsigned long,void*);
__declspec(dllimport) void* __stdcall LocalFree(void*);
}
}
extern "C" {
void *capture_file=(void*)-1;
extern const char capture_error_format[]="error : %s write error %s\r\n";
extern const char capture_open_format[]="%s open ...\r\n";
void __cdecl trace_capture_output(const char*,...);
__declspec(dllexport) int __fastcall capture_write(const void *data,unsigned size){
    std::lock_guard<Lock> lock(read_guard);
    if(capture_file==(void*)-1) return -1;
    unsigned long written;
    file_api::WriteFile(capture_file,data,size,&written,nullptr);
    if (size!=written) {
        file_api::CloseHandle(capture_file);
        return -2;
    }
    return 0;
}
__declspec(dllexport) int __fastcall capture_open(const char *name){
    std::lock_guard<Lock> lock(read_guard);
    wchar_t path[261]={};
    file_api::MultiByteToWideChar(932,0,name,-1,path,260);
    capture_file=file_api::CreateFileW(path,0x40000000,1,nullptr,2,0x80,nullptr);
    if(capture_file==(void*)-1){
        wchar_t *message=nullptr;
        file_api::FormatMessageW(0x1300,nullptr,file_api::GetLastError(),0x400,reinterpret_cast<wchar_t*>(&message),0,nullptr);
        trace_capture_output(capture_error_format,name,message);
        file_api::LocalFree(message);
        return -1;
    }
    trace_capture_output(capture_open_format,name);
    return 0;
}
}
__declspec(dllexport) int capture_worker(void*) {
    unsigned char *source=graphics.captureSource+graphics.capturePitch*graphics.cameras[2].offset.y+4*graphics.cameras[2].offset.x;
    unsigned char *dest=graphics.capturePixels;
    for(int y=viewport_size.height-1;y>=0;--y){
        unsigned char *row=source+y*graphics.capturePitch;
        for(int x=0;x<viewport_size.width;++x){
            std::memcpy(dest,row,4);
            row+=4;
            dest+=3;
        }
    }
    capture_open(graphics.capturePath);
    capture_write(graphics.bitmapFileHeader,14);
    capture_write(graphics.bitmapInfo,40);
    const int remainder=viewport_size.width*3%4;
    capture_write(graphics.capturePixels,viewport_size.width*viewport_size.height*3+(remainder?4-remainder:0));
    {
        std::lock_guard<Lock> lock(read_guard);
        if(capture_file!=(void*)-1) file_api::CloseHandle(capture_file);
    }
    if(auto*p=graphics.bitmapInfo){
        {std::lock_guard<Lock> lock(allocation_guard);std::free(p);}
        graphics.bitmapInfo=nullptr;
    }
    if(auto*p=graphics.capturePixels){
        {std::lock_guard<Lock> lock(allocation_guard);std::free(p);}
        graphics.capturePixels=nullptr;
    }
    if(auto*p=graphics.captureSource){
        {std::lock_guard<Lock> lock(allocation_guard);std::free(p);}
        graphics.captureSource=nullptr;
    }
    return 0;
}

#include "resource_log.h"
#include "file_source.h"
#include "lock_ops.h"
#include <cstring>
#include <thread>

struct BitmapInfoHeader {
    unsigned size;int width,height;unsigned short planes,bitCount;unsigned compression,imageSize;
    int xPixelsPerMeter,yPixelsPerMeter;unsigned colorsUsed,colorsImportant;
};
struct BitmapInfo {BitmapInfoHeader header;unsigned palette[1];};
static_assert(sizeof(BitmapInfoHeader)==40&&sizeof(BitmapInfo)==44);
extern "C" {
void __cdecl trace_snapshot(const char*,...);
extern const char snapshot_message[]="SnapShot! %s\n";
extern const char snapshot_unsupported[]="error : snapShotScreen\n";
extern const char snapshot_16bit[]="16bit \x82\xcd\x8e\xe6\x82\xe8\x8d\x9e\x82\xdf\x82\xc8\x82\xa2\r\n";
extern const char snapshot_info_error[]="snapShotScreen : \x8a\x6d\x95\xdb\x82\xb5\x82\xad\x82\xe8\r\n";
extern const char snapshot_pixel_error[]="snapShotScreen : \x8a\x6d\x95\xdb\x82\xb5\x82\xad\x82\xe8\r\n";
}
extern const char * __cdecl report_resource_failure(ResourceLog*,const char*,...);
__declspec(dllexport) int __stdcall capture_screen(const char *path){
    graphics.captureThreads[1].stopAndJoin();
    trace_snapshot(snapshot_message,path);
    TextureLevel *surface=nullptr;
    graphics.device->GetBackBuffer(0,0,0,&surface);
    if(!surface)return -1;
    unsigned char *header=graphics.bitmapFileHeader;
    std::memset(header,0,14);
    const unsigned short signature=0x4d42;
    const unsigned headerBytes=54;
    std::memcpy(header,&signature,2);
    std::memcpy(header+10,&headerBytes,4);
    std::memcpy(header+2,&headerBytes,4);
    strcpy_s(graphics.capturePath,260,path);
    switch(graphics.present.format){
        case 21:case 22:{
            graphics.bitmapInfo=static_cast<unsigned char*>(allocate_resource_bytes(sizeof(BitmapInfo),nullptr));
            if(!graphics.bitmapInfo){report_resource_failure(&resource_log,snapshot_info_error);break;}
            std::memset(graphics.bitmapInfo,0,sizeof(BitmapInfo));
            int stride=viewport_size.width*3;
            int rem=stride%4;
            int padded=stride+1+(rem?4-rem:0);
            graphics.capturePixels=static_cast<unsigned char*>(allocate_resource_bytes(padded*viewport_size.height,nullptr));
            if(!graphics.capturePixels){report_resource_failure(&resource_log,snapshot_pixel_error);break;}
            unsigned fileSize=headerBytes+padded*viewport_size.height;
            std::memcpy(header+2,&fileSize,4);
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.bitCount=24;
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.size=40;
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.width=viewport_size.width;
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.height=viewport_size.height;
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.planes=1;
            reinterpret_cast<BitmapInfo*>(graphics.bitmapInfo)->header.compression=0;
            MappedPixels rect;
            surface->LockRect(&rect,nullptr,0);
            graphics.captureSource=static_cast<unsigned char*>(allocate_resource_bytes(rect.pitch*backbuffer_size.height,nullptr));
            std::memcpy(graphics.captureSource,rect.bits,rect.pitch*backbuffer_size.height);
            graphics.capturePitch=rect.pitch;
            surface->UnlockRect();
            {
                std::lock_guard<Lock> outer(capture_guard);
                std::lock_guard<Lock> inner(capture_guard);
                graphics.captureThreads[1].detachIfJoinable();
                graphics.captureThreads[1].stopping=0;
                graphics.captureThreads[1].worker=std::thread(capture_worker,static_cast<void*>(nullptr));
            }
            break;
        }
        case 23:report_resource_failure(&resource_log,snapshot_16bit);break;
        default:report_resource_failure(&resource_log,snapshot_unsupported);return 1;
    }
    if(surface)surface->Release();
    return 0;
}
