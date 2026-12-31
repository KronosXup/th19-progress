struct ScriptAsset {
 unsigned short type;unsigned short count;
 unsigned char header[0xf0-4];int offsets[40];char data[1];
};
static_assert(__builtin_offsetof(ScriptAsset,data)==0x190);
__declspec(dllexport) int __stdcall f_546000(ScriptAsset** result,const char*path){
 auto* script=reinterpret_cast<ScriptAsset*>(Store::read(path,nullptr,0));
 *result=script;
 if(!script)return -1;
 for(int i=0;i<(*result)->count;++i){
  int& offset=(*result)->offsets[i];
  if(offset>=0)offset+=reinterpret_cast<int>((*result)->data);
 }
 return 0;
}
