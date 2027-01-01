#include <cstring>
struct CompressionNode {unsigned parent,left,right;};
static_assert(sizeof(CompressionNode)==12);
extern "C" {
CompressionNode compression_tree[8193];
extern unsigned char archive_sliding_window[8192];
}
__declspec(dllexport) void __fastcall spliceCompressionBranch(unsigned removed,unsigned replacement) {
    compression_tree[replacement].parent=compression_tree[removed].parent;
    auto &parent=compression_tree[compression_tree[removed].parent];
    if(parent.right==removed)parent.right=replacement;
    else parent.left=replacement;
    compression_tree[removed].parent=0;
}
__declspec(dllexport) void __fastcall replaceCompressionNode(unsigned old,unsigned replacement) {
    auto &parent=compression_tree[compression_tree[old].parent];
    if(parent.left==old)parent.left=replacement;
    else parent.right=replacement;
    compression_tree[replacement]=compression_tree[old];
    compression_tree[compression_tree[replacement].left].parent=replacement;
    compression_tree[compression_tree[replacement].right].parent=replacement;
    compression_tree[old].parent=0;
}
__declspec(dllexport) inline void __fastcall eraseCompressionNode(unsigned node) {
    if(!compression_tree[node].parent)return;
    unsigned right=compression_tree[node].right,left=compression_tree[node].left;
    if(!right){spliceCompressionBranch(node,left);return;}
    if(!left){spliceCompressionBranch(node,right);return;}
    while(compression_tree[left].right)left=compression_tree[left].right;
    eraseCompressionNode(left);
    replaceCompressionNode(node,left);
}
struct CompressionBits {
    unsigned char* cursor;
    unsigned value=0;
    unsigned char mask=0x80;
    inline void write(unsigned bits,unsigned count) {
        for(unsigned test=1u<<(count-1);test;test>>=1) {
            if(bits&test)value|=mask;
            mask>>=1;
            if(!mask){*cursor++=static_cast<unsigned char>(value);mask=0x80;value=0;}
        }
    }
};
static inline void insertCompressionNode(unsigned position,unsigned &bestIndex,int &bestLength) {
    bestLength=0;
    if(!position)return;
    unsigned node=compression_tree[8192].right;
    for(;;) {
        int n=0;
        int diff=0;
        for(;n<18;++n) {
            diff=int(archive_sliding_window[(position+n)&8191])-int(archive_sliding_window[(node+n)&8191]);
            if(diff)break;
        }
        if(n>=bestLength){bestLength=n;bestIndex=node;}
        if(n>=18){replaceCompressionNode(node,position);return;}
        unsigned &branch=diff<0?compression_tree[node].left:compression_tree[node].right;
        if(!branch) {
            branch=position;
            compression_tree[position]={node,0,0};
            return;
        }
        node=branch;
    }
}
unsigned char* compress_archive(const unsigned char *input,int length,unsigned *outSize) {
    auto *base=static_cast<unsigned char*>(allocate_resource_bytes(length*2,nullptr));
    if(!base)return nullptr;
    *outSize=0;
    std::memset(archive_sliding_window,0,sizeof archive_sliding_window);
    std::memset(compression_tree,0,sizeof compression_tree);
    unsigned look=0;
    const unsigned char *source=input;
    while(look<18 && source<input+length)archive_sliding_window[1+look++]=*source++;
    unsigned position=1;
    compression_tree[8192].right=1;
    compression_tree[1].parent=8192;
    compression_tree[1].left=0;
    compression_tree[1].right=0;
    unsigned bestIndex=0;
    int bestLength=0;
    CompressionBits bits{base};
    while(look>0) {
        unsigned count=static_cast<unsigned>(bestLength)<look?static_cast<unsigned>(bestLength):look;
        if(count<3){bits.write(1,1);bits.write(archive_sliding_window[position],8);count=1;}
        else {bits.write(0,1);bits.write(bestIndex,13);bits.write(count-3,4);}
        do {
            unsigned tail=(position+18)&8191;
            eraseCompressionNode(tail);
            if(source>=input+length)--look;
            else archive_sliding_window[tail]=*source++;
            position=(position+1)&8191;
            if(look)insertCompressionNode(position,bestIndex,bestLength);
            else bestLength=0;
        }while(--count);
    }
    bits.write(0,1);bits.write(0,13);
    *outSize=static_cast<unsigned>(bits.cursor-base);
    return base;
}
