struct ContactPoint {float x,y;ContactPoint():x(0),y(0){} ContactPoint(float a,float b):x(a),y(b){}};
static inline float contact_magnitude(float v){unsigned n=__builtin_bit_cast(unsigned,v);return __builtin_bit_cast(float,n&0x7fffffffu);}
static inline int segment_line(float* slope,float* intercept,float x,float y,float ex,float ey){
    if(contact_magnitude(ex-x)<0.01f){*slope=0;*intercept=x;return 1;}
    *slope=(ey-y)/(ex-x);
    *intercept=y-(ey-y)*x/(ex-x);
    return 0;
}
static inline void contact_swap(float&a,float&b){float t=a;a=b;b=t;}
static __declspec(noinline) bool segments_meet(float x1,float y1,float x2,float y2,float x3,float y3,float x4,float y4){
    float a=(x1-x2)*(y3-y1)+(y1-y2)*(x1-x3);
    float b=(x1-x2)*(y4-y1)+(y1-y2)*(x1-x4);
    if(a*b>0.f)return false;
    if(a==0&&b==0){
        if(x2<x1){contact_swap(x2,x1);contact_swap(y2,y1);}
        if(x4<x3){contact_swap(x4,x3);contact_swap(y4,y3);}
        return x1<=x4&&y1<=y4&&x3<=x2&&y3<=y2;
    }
    float c=(x3-x4)*(y1-y3)+(y3-y4)*(x3-x1);
    float d=(x3-x4)*(y2-y3)+(y3-y4)*(x3-x2);
    if(c*d>0.f)return false;
    return true;
}
static __declspec(noinline) int segment_intersection(float* ox,float* oy,float x1,float y1,float x2,float y2,float x3,float y3,float x4,float y4){
    if(!segments_meet(x1,y1,x2,y2,x3,y3,x4,y4))return 0;
    float a,b,c,d;
    int v1=segment_line(&a,&b,x1,y1,x2,y2);
    int v2=segment_line(&c,&d,x3,y3,x4,y4);
    float x,y;
    if(!v1){
        if(!v2){x=(d-b)/(a-c);y=(d-b)*a/(a-c)+b;}
        else{x=x3;y=a*x3+b;}
    }else if(v2){
        if(!(contact_magnitude(x1-x3)<0.001f))return 0;
        x=x1;y=y1;
    }else{x=x1;y=c*x1+d;}
    *ox=x;*oy=y;
    return 1;
}
static __declspec(noinline) void rotate_corners(ContactPoint *dst,const ContactPoint *src,float angle){
    float sn=float(runtime_sin(double(angle)));
    float cs=float(runtime_cos(double(angle)));
    int count=4;
    do{
        ContactPoint v{cs*src->x-sn*src->y,cs*src->y+sn*src->x};
        dst->x=v.x;dst->y=v.y;++src;++dst;
    }while(--count);
}
static const int rect_edges[4][2]={{0,1},{1,2},{2,3},{3,0}};
static int intersect_rectangle(Vec *first,Vec *second,const Vec *point,float angle,float center_x,float center_y,float width,float height,float rotation){
    ContactPoint corners[4];corners[0].x=-width/2.f;corners[0].y=-height/2.f;corners[1].x=-width/2.f;corners[1].y=height/2.f;corners[2].x=width/2.f;corners[2].y=height/2.f;corners[3].x=width/2.f;corners[3].y=-height/2.f;
    if(angle!=0.f)rotate_corners(corners,corners,rotation);
    for(auto &v:corners){v.x+=center_x;v.y+=center_y;}
    ContactPoint line[3];line[0].x=point->x;line[0].y=point->y;line[1].x=1000.f;line[1].y=0;
    float sn=float(runtime_sin(double(angle)));
    float cs=float(runtime_cos(double(angle)));
    line[2].x=line[1].x*cs-line[1].y*sn;line[2].y=line[1].x*sn+line[1].y*cs;
    ContactPoint lo{line[0].x-line[2].x,line[0].y-line[2].y},hi{line[0].x+line[2].x,line[0].y+line[2].y};
    struct HitPoint {float x,y,z;HitPoint():x(0),y(0),z(0){}};HitPoint intersections[2];
    int found=0;
    for(const int (*edge)[2]=rect_edges;edge!=rect_edges+4;++edge){
        HitPoint *out=&intersections[found];
        auto &a=corners[(*edge)[0]],&b=corners[(*edge)[1]];
        if(segment_intersection(&out->x,&out->y,lo.x,lo.y,hi.x,hi.y,a.x,a.y,b.x,b.y)){
            if(++found>=2)break;
        }
    }
    if(!found)return 0;
    if(found==2){
        float ax=lo.x-intersections[0].x,ay=lo.y-intersections[0].y;
        float bx=lo.x-intersections[1].x,by=lo.y-intersections[1].y;
        if(bx*bx+by*by>ax*ax+ay*ay){
            first->x=intersections[0].x;first->y=intersections[0].y;
            second->x=intersections[1].x;second->y=intersections[1].y;
        }else{
            first->x=intersections[1].x;first->y=intersections[1].y;
            second->x=intersections[0].x;second->y=intersections[0].y;
        }
    }else{
        first->x=second->x=intersections[0].x;
        first->y=second->y=intersections[0].y;
    }
    return 1;
}


static int clip_circle(float *nearby,float *far,const Vec *origin,float angle,const Vec *center,float radius) {
    const float dx=center->x-origin->x,dy=center->y-origin->y;
    const float s=wave_sin(-angle),c=wave_cos(-angle);
    const float x=c*dx-s*dy,y=s*dx+c*dy;
    if(float(runtime_abs(y))>radius || x< -radius || (x<0.f && x*x+y*y>radius*radius)) {
        *nearby=*far=0;return 0;
    }
    float u=y/radius;float span=support_405000(1.f-u*u)*radius;
    *nearby=x-span;*far=x+span;return 1;
}
