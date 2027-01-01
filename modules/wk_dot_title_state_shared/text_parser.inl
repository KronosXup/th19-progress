namespace lines768 {
__declspec(noinline) char * __cdecl f_555150(char *dest, char *source, int *remaining) {
    char *cursor=source;
    char current=*cursor;
    while (current!='\n' && current!='\r' && *remaining) {
        ++cursor;
        --*remaining;
        current=*cursor;
    }
    if (*remaining) {
        *cursor=0;
        text_copy(dest,64,source);
        ++cursor;
        --*remaining;
        while ((*cursor=='\n' || *cursor=='\r') && *remaining) {
            ++cursor;
            --*remaining;
        }
    }
    return cursor;
}
struct TitleLine {
    char text[64];
    unsigned short attributes;
};
struct TitleText {
    TitleLine titles[32], subtitles[32];
    TitleLine details[32*8];
};
static_assert(sizeof(TitleLine)==0x42 && sizeof(TitleText)==0x5280);
// Actual parsing portion of the initialization branch (not a claim about
// the larger 555200 entry or the resource/graphics stages).
__declspec(dllexport) int __cdecl parse_title_records(TitleText *records, char *source, int remaining) {
    int count=0;
    if (remaining>0) {
        auto *title=records->titles;
        auto *subtitle=records->subtitles;
        auto *detail=records->details;
        do {
            char current=*source;
            if(current=='@') {
                source=f_555150(title->text,source+1,&remaining);
                source=f_555150(subtitle->text,source,&remaining);
                for(int i=0;i<8;++i) {
                    source=f_555150(detail->text,source,&remaining);
                    ++detail;
                }
                ++count;
                ++title;
                ++subtitle;
            } else {
                source=const_cast<char*>(f_5551b0(source,&remaining));
            }
        } while(remaining>0);
    }
    return count;
}
}
