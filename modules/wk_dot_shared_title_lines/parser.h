#pragma once
struct AbilityDefinition { const char *name;int textIndex;int metadata[6];};
extern "C" {
extern const AbilityDefinition abilities[40];
extern const char ability_file[];
char* __cdecl loadAbilityText(const char*,int*,int);
int __cdecl text_copy(char*,unsigned,const char*);
struct Guard {unsigned words[11];int depth;};
extern Guard assetHeapLock;
int __cdecl acquire(Guard*);
int __cdecl release(Guard*);
void __cdecl freeAsset(void*);
__declspec(noreturn) void __cdecl assetError(int);
}
struct AbilityTexts {
 char rows[40][9][64];
 __declspec(dllexport) int load();
};
