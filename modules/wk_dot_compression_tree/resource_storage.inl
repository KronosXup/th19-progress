extern "C" {
__declspec(dllexport) void *__stdcall allocate_resource_bytes(unsigned n,const char*) {
    std::lock_guard<Lock> lock(allocation_guard);
    return std::malloc(n);
}
}
extern "C" __declspec(dllexport) void __stdcall free_resource_bytes(void *p) { if(p) {std::lock_guard<Lock> lock(allocation_guard); std::free(p);} }

