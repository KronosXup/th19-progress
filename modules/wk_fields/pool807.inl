extern "C" void *__cdecl pool_allocate(unsigned);
namespace pool807 {
struct Pool;
struct Chunk { Chunk *previous; };
struct FreeHeader {
    FreeHeader *next;
    Pool *owner;
};
struct Pool {
    FreeHeader *head;
    unsigned size, count, reserve;
    Chunk *chunks;
    __declspec(dllexport) __declspec(noinline) void f_443d10(unsigned n) {
        const unsigned stride=size+sizeof(FreeHeader);
        const unsigned bytes=stride*n;
        auto *block=static_cast<Chunk *>(pool_allocate(bytes+sizeof(Chunk)));
        block->previous=chunks;
        auto *node=reinterpret_cast<FreeHeader *>(block+1);
        chunks=block;
        auto *next=reinterpret_cast<FreeHeader *>(reinterpret_cast<char *>(node)+stride);
        head=node;
        node->next=node+size;
        while (reinterpret_cast<unsigned>(next)-reinterpret_cast<unsigned>(head)<bytes) {
            node->next=next;
            node->owner=this;
            node=next;
            next=reinterpret_cast<FreeHeader *>(reinterpret_cast<char *>(next)+stride);
        }
        node->owner=this;
        node->next=nullptr;
    }
    __declspec(dllexport) void *f_443cc0() {
        if (!head) f_443d10(count);
        FreeHeader *node=head;
        head=node->next;
        if (!head) {
            unsigned n=reserve;
            if (!n || n>=count) n=count;
            f_443d10(n);
            count+=n;
            node->next=head;
        }
        return node+1;
    }
    __declspec(dllexport) void f_443d80(void *payload) {
        auto *node=static_cast<FreeHeader *>(payload)-1;
        node->next=head;
        head=node;
    }
    __declspec(dllexport) void f_443da0(unsigned x,unsigned y,unsigned z) {
        size=x; count=y; reserve=z;
    }
    __declspec(dllexport) void f_443dc0(unsigned x) {
        reserve=x;
    }
};
static_assert(sizeof(FreeHeader)==8);
static_assert(sizeof(Pool)==20);
}
