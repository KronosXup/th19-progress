extern "C" {
void *__stdcall allocate_resource_bytes(unsigned n,const char*) {
    std::lock_guard<Lock> lock(allocation_guard);
    return std::malloc(n);
}
}
unsigned PackedStore::size_of(const char *name) const {auto *entry=lookup(name);return entry?entry->decoded_size:0;}
extern "C" void __stdcall free_resource_bytes(void *p) { if(p) {std::lock_guard<Lock> lock(allocation_guard); std::free(p);} }

PackedEntry *PackedStore::find_entry(const char *name) const {return lookup(name);}
