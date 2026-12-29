extern "C" int __cdecl text_copy(char*,unsigned,const char*);
__declspec(dllexport) void f_430e90() {
    auto *q=paired_state;
    q->actions.append(6);
    q->actions.append(8);
    q->flags |= 1u;
}
void Pair::f_430ec0() { text_copy(active_name,sizeof(active_name),pending_name); }
void Pair::f_431000(int value) {
    const int next=value %4;
    if (threshold!=next) {
        threshold=next;
        pending=0;
    }
}
__declspec(dllexport) unsigned* __stdcall f_563160(int index) {
    auto *q=paired_state;
    const unsigned offset=q->side ? 0xf04 : 0xee4;
    return reinterpret_cast<unsigned*>(reinterpret_cast<u8*>(q)+offset)+index;
}
static_assert(__builtin_offsetof(Pair,active_name)==0x720);
static_assert(__builtin_offsetof(Pair,pending_name)==0x820);
