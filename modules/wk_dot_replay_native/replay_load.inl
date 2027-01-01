#include <cstring>
#include <cstdlib>
extern "C" {
extern unsigned runtime_file_flags;
extern const char replay_file_pattern[];
extern void *capture_file;
extern void __cdecl trace_file_read(const char*,...);
__declspec(dllexport) int close_current_file() {
    std::lock_guard<Lock> lock(read_guard);
    if(capture_file!=(void*)-1)file_api::CloseHandle(capture_file);
    return 0;
}
__declspec(dllexport) unsigned char* __fastcall read_current_bytes(unsigned count) {
    std::lock_guard<Lock> lock(read_guard);
    if(capture_file==(void*)-1)return nullptr;
    auto *data=static_cast<unsigned char*>(allocate_resource_bytes(count,nullptr));
    if(data){
        unsigned long actual;
        file_api::ReadFile(capture_file,data,count,&actual,nullptr);
    }else file_api::CloseHandle(capture_file);
    return data;
}
}
int ReplayInf::load(const char *name) {
    unsigned char *encoded;
    strcpy_s(filename,sizeof filename,name);
    if(!(runtime_file_flags&0x80)) {
        _chdir(captureDirectory);
        char path[4096];
        format_snapshot(path,sizeof path,replay_file_pattern,name);
        if(!path_exists(path)){_chdir(restoreDirectory);return -1;}
        bool failed;
        {
            std::lock_guard<Lock> lock(read_guard);
            wchar_t wide[261]={};
            file_api::MultiByteToWideChar(932,0,path,-1,wide,260);
            capture_file=file_api::CreateFileW(wide,0x80000000,1,nullptr,3,0x08000080,nullptr);
            if(capture_file==(void*)-1){
                wchar_t *message=nullptr;
                file_api::FormatMessageW(0x1300,nullptr,file_api::GetLastError(),0x400,reinterpret_cast<wchar_t*>(&message),0,nullptr);
                trace_file_read(capture_error_format,path,message);
                file_api::LocalFree(message);
                failed=true;
            }else{trace_file_read(capture_open_format,path);failed=false;}
        }
        if(failed){_chdir(restoreDirectory);return -1;}
        archive=reinterpret_cast<ReplayArchiveHeader*>(read_current_bytes(sizeof(ReplayArchiveHeader)));
        if(archive->magic!=0x72383174 || archive->version!=6){
            close_current_file();_chdir(restoreDirectory);return -1;
        }
        encoded=read_current_bytes(archive->encodedSize);
        close_current_file();
    }else{
        unsigned size;
        archive=reinterpret_cast<ReplayArchiveHeader*>(Store::read(name,&size,0));
        encoded=reinterpret_cast<unsigned char*>(archive+1);
    }
    decoded=static_cast<unsigned char*>(allocate_resource_bytes(archive->decodedSize,nullptr));
    decrypt_payload(encoded,archive->encodedSize,0x5c,0xe1,0x400,archive->encodedSize);
    decrypt_payload(encoded,archive->encodedSize,0x7d,0x3a,0x100,archive->encodedSize);
    decompress_payload(encoded,archive->encodedSize,decoded,archive->decodedSize);
    body=reinterpret_cast<ReplayBodyHeader*>(decoded);
    auto *stage=reinterpret_cast<TimingSeries*>(decoded+0x140);
    for(int i=0;i<((body->stages>=7)?6:body->stages);++i){
        auto &channel=channels[stage->stage];
        channel.series=stage;
        channel.records=reinterpret_cast<unsigned char*>(stage)+0x2558;
        channel.afterInputs=channel.records+stage->recordCount*6;
        stage=reinterpret_cast<TimingSeries*>(reinterpret_cast<unsigned char*>(stage)+0x2558+stage->recordBytes);
    }
    if(!(runtime_file_flags&0x80) && encoded) {
        std::lock_guard<Lock> lock(allocation_guard);
        std::free(encoded);
    }
    _chdir(restoreDirectory);
    return 0;
}
