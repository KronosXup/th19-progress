
void __cdecl operator delete(void *) noexcept;
inline void release_storage(void *ptr) {
    if (enter(&allocation_guard) != 0)
        raise_error(5);
    if (allocation_guard.depth == 0x7fffffff) {
        --allocation_guard.depth;
        raise_error(6);
    }
    ::operator delete(ptr);
    leave(&allocation_guard);
}
template <typename T> inline void dispose(T *ptr) {
    if (ptr) {
        ptr->finish(0);
        release_storage(ptr);
    }
}
__declspec(dllexport) void __stdcall release_cpu(Disposable *p) { dispose(p); }
