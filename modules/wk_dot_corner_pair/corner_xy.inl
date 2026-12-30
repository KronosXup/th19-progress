void f_4c8c30(Vec *out,float u,float v,float sine,float cosine,float x,float y) {
    out->x = u*cosine - v*sine + x;
    out->y = u*sine + v*cosine + y;
}
Vec *DrawItem::f_4c8c70(Vec *out,float u,float v,float sine,float cosine,float x,float y) {
    out->x = u*cosine - v*sine + x;
    out->y = u*sine + v*cosine + y;
    return out;
}
extern "C" __declspec(dllexport) Vec *project_corners(DrawItem* owner, Vec *dst, const Vec *local, float sine,float cosine,const Vec *center) {
    f_4c8c30(dst,local->x,local->y,sine,cosine,center->x,center->y);
    ++local;
    return owner->f_4c8c70(dst+1,local->x,local->y,sine,cosine,center->x,center->y);
}
