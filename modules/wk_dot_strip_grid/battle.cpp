#include "stream.h"
void StripGrid::f_505940() {
    if (rows) {
        const StageVertex *src=vertices;
        for (int row=0;row<rows-1;++row) {
            auto *dst=strips[row]->vertices;
            for(int col=0;col<columns;++col) {
                *dst++=*src;
                *dst++=src[columns];
                ++src;
            }
        }
    }
}

__declspec(dllexport) int __cdecl f_506920(StripDrawItem *sprite) { sprite->grid->f_505940(); return 0; }
