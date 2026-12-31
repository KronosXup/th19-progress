#pragma once
struct BitmapFormat { int code,bits; unsigned alpha,red,green,blue; };
extern "C" BitmapFormat glyph_formats[7];
struct BitmapCache {
    __declspec(dllexport) BitmapFormat *f_4b3d30(int code);
};
