extern "C" int menu_index807;
__declspec(dllexport) int f_412af0() { return menu_index807=bounds::clamp(menu_index807,0,9); }
namespace menu807 {
struct Mode {
    unsigned char prefix[0x194];
    int first,second;
    __declspec(dllexport) bool f_412310() const { return first==2 && second==3; }
};
}
