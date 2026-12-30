__declspec(dllexport) void release_tile_buffer() {
    Anm *owner=animation;
    if(owner->tile_buffer) {
        owner->tile_buffer->Release();
        owner->tile_buffer=nullptr;
    }
}
