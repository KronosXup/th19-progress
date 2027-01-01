namespace lines768 {
__declspec(dllexport) const char* __fastcall f_5551b0(const char *p,int *remaining) {
    while (*p != '\n' && *p != '\r' && *remaining) { ++p; --*remaining; }
    if (*remaining) while ((*p == '\n' || *p == '\r') && *remaining) { ++p; --*remaining; }
    return p;
}

}
