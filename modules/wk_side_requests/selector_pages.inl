
// The same nine-page selector and separate overlay used by the visibility methods.
struct Selector {
    u8 other[0x5a00];
    Handle pages[9], overlay;
};
static_assert(__builtin_offsetof(Selector, overlay) == 0x5a24);
extern "C" Selector *selector;

inline Handle new_page(int index) {
    Handle result;
    segment_bank->f_4cb960(&result, segment_bank->number, index, nullptr, 0.f, -1, 4, nullptr);
    return result;
}
__declspec(dllexport) int __cdecl f_4e3df0() {
    Selector *menu = selector;
    menu->pages[0] = new_page(12);
    menu->pages[1] = new_page(13);
    return 0;
}
