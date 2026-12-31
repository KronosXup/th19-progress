#include "parser.h"
extern "C" {
__declspec(noreturn) void __cdecl __fastfail(unsigned);
Guard assetHeapLock;
char* __cdecl loadAbilityText(const char*,int* n,int){*n=0;__fastfail(7);return nullptr;}
int __cdecl text_copy(char* to,unsigned size,const char* from){
 if(!to||!size||!from){if(to&&size)*to=0;__fastfail(7);return 22;}
 for(unsigned i=0;i<size;++i){to[i]=from[i];if(!to[i])return 0;}
 *to=0;__fastfail(7);return 34;
}
int __cdecl acquire(Guard*g){++g->depth;return 0;}
int __cdecl release(Guard*g){--g->depth;return 0;}
void __cdecl freeAsset(void*){__fastfail(7);}
__declspec(noreturn) void __cdecl assetError(int){__fastfail(7);}
const char ability_file[]="ability.txt";
}
extern "C" const AbilityDefinition abilities[40]={
{"POWERUP",0,{1,999,1,5,6,1}},
{"REIMU1",1,{1,999,1,7,8,1}},
{"REIMU2",2,{1,999,1,9,10,1}},
{"MARISA1",3,{1,999,1,11,12,1}},
{"MARISA2",4,{1,999,1,13,14,1}},
{"SANAE1",5,{1,999,1,15,16,1}},
{"SANAE2",6,{1,999,1,17,18,1}},
{"RAN1",7,{1,999,1,19,20,1}},
{"RAN2",8,{1,999,1,21,22,1}},
{"AUN1",9,{1,999,1,23,24,1}},
{"AUN2",10,{1,999,1,25,26,1}},
{"NAZRIN1",11,{1,999,1,27,28,1}},
{"NAZRIN2",12,{1,999,1,29,30,1}},
{"SEIRAN1",13,{1,999,1,31,32,1}},
{"SEIRAN2",14,{1,999,1,33,34,1}},
{"ORIN1",15,{1,999,1,35,36,1}},
{"ORIN2",16,{1,999,1,37,38,1}},
{"TSUKASA1",17,{1,999,1,39,40,1}},
{"TSUKASA2",18,{1,999,1,41,42,1}},
{"MAMIZOU1",19,{1,999,1,43,44,1}},
{"MAMIZOU2",20,{1,999,1,45,46,1}},
{"YACHIE1",21,{1,999,1,47,48,1}},
{"YACHIE2",22,{1,999,1,49,50,1}},
{"SAKI1",23,{1,999,1,51,52,1}},
{"SAKI2",24,{1,999,1,53,54,1}},
{"TOUTETSU1",25,{1,999,1,55,56,1}},
{"TOUTETSU2",26,{1,999,1,57,58,1}},
{"SUIKA1",27,{1,999,1,59,60,1}},
{"SUIKA2",28,{1,999,1,61,62,1}},
{"BITEN1",29,{1,999,1,63,64,1}},
{"BITEN2",30,{1,999,1,65,66,1}},
{"ENOKO1",31,{1,999,1,67,68,1}},
{"ENOKO2",32,{1,999,1,69,70,1}},
{"CHIYARI1",33,{1,999,1,71,72,1}},
{"CHIYARI2",34,{1,999,1,73,74,1}},
{"HISAMI1",35,{1,999,1,75,76,1}},
{"HISAMI2",36,{1,999,1,77,78,1}},
{"ZANMU1",37,{1,999,1,79,80,1}},
{"ZANMU2",38,{1,999,1,81,82,1}},
{"BACK",40,{1,999,1,3,4,0}}
};