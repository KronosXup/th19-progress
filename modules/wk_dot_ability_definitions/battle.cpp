#include "definitions.h"
extern "C" int __cdecl strcmp(const char*,const char*);
__declspec(dllexport) AbilityDefinition* __fastcall f_4de7c0(const char* name){
    for(int i=0;i<39;++i){
        if(strcmp(abilities[i].name,name)==0)return &abilities[i];
    }
    return &abilities[39];
}
__declspec(dllexport) AbilityDefinition* __fastcall f_4de830(int id){
    for(int i=0;i<41;++i){
        if(abilities[i].textIndex==id)return &abilities[i];
    }
    return &abilities[39];
}
