#include "parser.h"
static inline bool separator(char c){return c=='\n'||c=='\r'||c=='\f';}
char* f_4e40a0(char* out,char* text,int* remaining){
 *out=0;
 char* cursor=text;
 while(*cursor!='\n'&&*cursor!='\r'&&*cursor!='\f'){
  if(!*remaining)return cursor;
  ++cursor;--*remaining;
 }
 if(*remaining){
  *cursor=0;text_copy(out,256,text);++cursor;--*remaining;
  while(true){if(!separator(*cursor)||!*remaining)break;++cursor;--*remaining;}
 }
 return cursor;
}
char* skip_line(char* cursor,int* remaining){
 while(*cursor!='\n'&&*cursor!='\r'&&*cursor!='\f'&&*remaining){++cursor;--*remaining;}
 if(*remaining)while(separator(*cursor)&&*remaining){++cursor;--*remaining;}
 return cursor;
}
extern "C" int __cdecl strcmp(const char*,const char*);
int AbilityTexts::load(){
 int remain;
 char* allocation=loadAbilityText(ability_file,&remain,0);
 char* cursor=allocation;
 char line[256];
 if(remain>0){
  do{
   if(*cursor=='\\')break;
   if(*cursor=='#'||*cursor!='@'){
    cursor=skip_line(cursor,&remain);
   }else{
read_header:
    --remain;cursor=f_4e40a0(line,cursor+1,&remain);
    int key=0;
    for(;key<39;++key)if(strcmp(abilities[key].name,line)==0)break;
    const int* number=&abilities[key].textIndex;
    if(*number<40){
     if(remain>0){
      for(int row=0;row<8;++row){
       while(*cursor=='#'){
        do{
         if(*cursor=='\r'||*cursor=='\f')break;
         if(!remain)goto done;
         ++cursor;--remain;
        }while(*cursor!='\n');
        if(!remain)goto done;
        while(separator(*cursor)&&remain){++cursor;--remain;}
        if(remain<1)goto done;
       }
       if(*cursor=='@')goto read_header;
       cursor=f_4e40a0(line,cursor,&remain);
       text_copy(rows[*number][row],64,line);
       if(remain<1)goto done;
      }
     }else break;
    }
   }
  }while(remain>0);
 }
done:
 if(allocation){
  if(acquire(&assetHeapLock))assetError(5);
  if(assetHeapLock.depth==0x7fffffff){--assetHeapLock.depth;assetError(6);}
  freeAsset(allocation);release(&assetHeapLock);
 }
 return 0;
}
