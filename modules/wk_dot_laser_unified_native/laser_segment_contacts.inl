namespace beam_sections {
using Point=Pair;
inline float square(float n){return n*n;}
void turn_corners(Point *dst, const Point *src, float angle, unsigned n = 4) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    if (!n)
        return;
    do {
        float rx = cs * src->x - sn * src->y;
        float ry = cs * src->y + sn * src->x;
        dst->x = rx;
        dst->y = ry;
        ++dst;
        ++src;
    } while (--n);
}
inline float axis_length(float value) { return value < 0.f ? -value : value; }
struct Corners {
    Point points[4];
    inline Corners() {
        int remaining = 4;
        auto *p = points;
        do {
            p->x = 0;
            p->y = 0;
            ++p;
        } while (--remaining);
    }
};
bool any_corner(float x, float y, float w, float h, float heading, Point *points) {
    Corners values;
    Point *local = values.points;
    for (int i = 0; i < 4; ++i) {
        local[i].x = points[i].x - x;
        local[i].y = points[i].y - y;
    }
    if (heading != 0)
        turn_corners(local, local, -heading);
    if (axis_length(local[0].x) <= w / 2 && axis_length(local[0].y) <= h / 2)
        return true;
    if (axis_length(local[1].x) <= w / 2 && axis_length(local[1].y) <= h / 2)
        return true;
    if (axis_length(local[2].x) <= w / 2 && axis_length(local[2].y) <= h / 2)
        return true;
    if (axis_length(local[3].x) <= w / 2 && axis_length(local[3].y) <= h / 2)
        return true;
    return false;
}

struct EdgeIndices {
    int first, second;
};
constexpr EdgeIndices box_order[4]={{0,1},{1,2},{2,3},{3,0}};

inline void rectangle_outline(Point *p, float w, float h, float direction) {
    p[0] = {-w / 2.f, -h / 2.f};
    p[1] = {-w / 2.f, h / 2.f};
    p[2] = {w / 2.f, h / 2.f};
    p[3] = {w / 2.f, -h / 2.f};
    if (direction != 0.f)
        turn_corners(p, p, direction);
}

bool rotated_boxes(float x, float y, float w, float h, float heading, float px, float py, float pw, float ph,
              float angle) {
    Corners left, right;
    float distance = float(runtime_sqrt(double(square(x - px) + square(y - py))));
    float first = float(runtime_sqrt(double(square(w / 2.f) + square(h / 2.f))));
    float second = float(runtime_sqrt(double(square(pw / 2.f) + square(ph / 2.f))));
    if (distance >= first + second)
        return false;

    rectangle_outline(left.points, w, h, heading);
    rectangle_outline(right.points, pw, ph, angle);
    for (int i = 0; i != 4; ++i) {
        left.points[i].x += x;
        left.points[i].y += y;
        right.points[i].x += px;
        right.points[i].y += py;
    }
    if (any_corner(x, y, w, h, heading, right.points))
        return true;
    if (any_corner(px, py, pw, ph, angle, left.points))
        return true;
    for (const auto &u : box_order) {
        for (const auto &v : box_order) {
            const auto &a = left.points[u.first];
            const auto &b = left.points[u.second];
            const auto &c = right.points[v.first];
            const auto &d = right.points[v.second];
            if (LineWalls::intersects(a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y))
                return true;
        }
    }
    return false;
}

}

int LaserLineInf::contact11(const Vec *c,const Vec *s,float rotation,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2<=extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::rotated_boxes(c->x,c->y,s->x,s->y,rotation,sample.x,sample.y,step.x,step.y,heading))continue;
        marks[count]=1;++hits;++arena->view->removed;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=30)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        if(hits==count)bits.phase=1;
        else divide_at_sections(marks,count);
    }
    return hits;
}
int LaserInfiniteInf::contact11(const Vec *c,const Vec *s,float rotation,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2<=extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::rotated_boxes(c->x,c->y,s->x,s->y,rotation,sample.x,sample.y,step.x,step.y,heading))continue;
        marks[count]=1;++hits;++arena->view->removed;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        divide_at_sections(marks,count);
    }
    return hits;
}

// Surviving beam runs are contiguous; marks rather than appearance decide which pieces exist.
int LaserLineInf::divide_at_sections(unsigned char *marks,int count) {
    const float stride=16.f, minimum=1.5f*stride;
    const Vec start=location;
    Vec step{};motion_polar(step,heading,stride/2.f); step=step*2.f;
    int at=0;
    while(at<count && marks[at])++at;
    if(at) {
        location+=step*float(at);
        extent-=float(at)*stride;
        if(!(extent>minimum)){bits.phase=1;return 1;}
        reflected.width=extent;
        end_only=float(at)*stride;
    }
    int kept=0;
    while(at<count && !marks[at]){++at;++kept;}
    if(at==count)return 0;
    const float length=float(kept)*stride;
    reflected.width-=extent-length;extent=length;
    if(extent<minimum)bits.phase=1;
    while(at<count) {
        if(marks[at]){++at;continue;}
        const int first=at;
        while(at<count && !marks[at])++at;
        const float span=float(at-first)*stride;
        if(span>minimum){
            LineFieldLaser child=reflected;
            child.delta=child.width=span;
            child.position=start+step*float(first);
            arena->lasers->create_from(false,child);
        }
    }
    return 0;
}
int LaserInfiniteInf::divide_at_sections(unsigned char *marks,int count) {
    constexpr float stride=16.f;
    Vec step{};motion_polar(step,heading,stride/2.f);step=step*2.f;
    int at=0;
    while(at<count&&marks[at])++at;
    if(at)extent=0.f;
    else{
        while(at<count&&!marks[at])++at;
        if(at==count)return 0;
        extent=float(at)*stride;
    }
    while(at<count) {
        if(marks[at]){++at;continue;}
        const int first=at;
        while(at<count && !marks[at])++at;
        LineFieldLaser child;clear_bytes(&child,0,sizeof(child));child.group=-1;child.script=-1;child.speed=8.f;
        child.position=location+step*float(first);
        child.width=child.delta=float(at-first)*stride;
        child.angle=heading;child.last=beam_width;child.first=packet.width-float(first)*stride;
        child.resource=packet.resource;child.variant=packet.variant;child.flags=(packet.flags>>1)&1;
        child.mode=field_side;
        arena->lasers->create_from(false,child);
    }
    return 0;
}

int LaserLineInf::contact(const Vec *center,float radius,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    const float squared_radius=radius*radius;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 <= extent; at+=stride,++count,sample+=step) {
        const float dx=center->x-sample.x, dy=center->y-sample.y;
        if(dx*dx+dy*dy>squared_radius)continue;
        marks[count]=1;++hits;++arena->view->removed;
        
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        if(hits==count)bits.phase=1; else divide_at_sections(marks,count);
    }
    return hits;
}

int LaserInfiniteInf::contact(const Vec *center,float radius,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    const float squared_radius=radius*radius;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 < extent; at+=stride,++count,sample+=step) {
        const float dx=center->x-sample.x, dy=center->y-sample.y;
        if(dx*dx+dy*dy>squared_radius)continue;
        marks[count]=1;++hits;++arena->view->removed;
        if(-148.f>=sample.x+32.f || sample.x-32.f>=148.f || 0.f>=sample.y+32.f || sample.y-32.f>=448.f)continue;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        divide_at_sections(marks,count);
    }
    return hits;
}

int LaserLineInf::cancel(int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,location.z+step.z};
    step=step*2.f;
    int count=0;
    for(float at=stride/2; at+stride/2 < extent; at+=stride,++count,sample+=step) {
        
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    state=1;
    return count;
}

int LaserInfiniteInf::cancel(int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,location.z+step.z};
    step=step*2.f;
    int count=0;
    for(float at=stride/2; at+stride/2 < extent; at+=stride,++count,sample+=step) {
        if(-148.f>=sample.x+16.f || sample.x-16.f>=148.f || 0.f>=sample.y+16.f || sample.y-16.f>=448.f)continue;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    state=1;
    return count;
}

__declspec(noinline) bool beam_overlaps_ellipse(float x, float y, float width, float height, float heading, float cx,
                                   float cy, float a, float b, float angle) {
    float ellipse_extent = a > b ? a : b, rect_extent = width > height ? width : height;
    Pair sample{};
    Pair center = ellipse_rotate(x - cx, y - cy, -angle);
    float tilt = wrap(heading - angle);
    Pair size = ellipse_rotate(width, height, tilt);
    if (rect_extent > ellipse_extent) {
        int count = int(a + b) / 4;
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, heading, a, b);
            heading += pi * 2.f / float(count);
            if (size.x / 2.f > beam_sections::axis_length(sample.x - center.x) &&
                size.y / 2.f > beam_sections::axis_length(sample.y - center.y))
                return true;
        }
    } else {
        int count = int(rect_extent / 8.f);
        if (count < 3)
            count = 3;
        float dy = -size.y / 2.f;
        for (int i = 0; i < count; i++) {
            float dx = -size.x / 2.f;
            for (int j = 0; j < count; j++) {
                if (ellipse_contains(center.x + dx, center.y + dy, 0.f, 0.f, a, b, 0.f))
                    return true;
                dx += size.x / float(count - 1);
            }
            dy += size.y / float(count - 1);
        }
    }
    return false;
}

int LaserLineInf::contact15(const Vec *center,float a,float b,float angle,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 <= extent; at+=stride,++count,sample+=step) {
        if(!beam_overlaps_ellipse(sample.x,sample.y,step.x,step.y,heading,center->x,center->y,a,b,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        if(hits==count)bits.phase=1; else divide_at_sections(marks,count);
    }
    return hits;
}

int LaserInfiniteInf::contact15(const Vec *center,float a,float b,float angle,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 < extent; at+=stride,++count,sample+=step) {
        if(!beam_overlaps_ellipse(sample.x,sample.y,step.x,step.y,heading,center->x,center->y,a,b,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        if(-148.f>=sample.x+32.f || sample.x-32.f>=148.f || 0.f>=sample.y+32.f || sample.y-32.f>=448.f)continue;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        divide_at_sections(marks,count);
    }
    return hits;
}

namespace beam_sections {
struct BeamVertex {
    float x, y, z;
    inline BeamVertex() : x(0), y(0), z(0) {}
    inline BeamVertex(float u, float v, float w) : x(u), y(v), z(w) {}
    inline void rotate(const BeamVertex &source, float heading) {
        float s = wave_sin(heading);
        float c = wave_cos(heading);
        x = c * source.x - s * source.y;
        y = s * source.x + c * source.y;
    }
    inline void translate(const BeamVertex &center) {
        x += center.x;
        y += center.y;
        z += center.z;
    }
};
template <bool Inside>
inline bool polygon_edges(float x1, float y1, float x2, float y2, float cx, float cy,
                          int count, float radius, float angle) {
    BeamVertex line[2];
    BeamVertex center{cx, cy, 0.f};
    BeamVertex axis{radius, 0.f, 0.f};
    for (int i = 0; i < count; ++i) {
        line[0].rotate(axis, angle);
        angle = wrap(angle + pi * 2.f / float(count));
        line[1].rotate(axis, angle);
        line[0].translate(center);
        line[1].translate(center);
        if (LineWalls::intersects(line[0].x, line[0].y, line[1].x, line[1].y, x1, y1, x2, y2))
            return !Inside;
    }
    return Inside;
}
__declspec(noinline) bool star_cross(float x1, float y1, float x2, float y2, int n, float cx, float cy,
                                   float r1, float r2, float a) {
    BeamVertex line[2];
    BeamVertex center{cx, cy, 0.f};
    BeamVertex first{r1, 0.f, 0.f};
    BeamVertex second{r2, 0.f, 0.f};
    const int total = 2 * n;
    for (int i = 0; i < total; ++i) {
        line[0].rotate((i & 1) == 0 ? first : second, a);
        a = wrap(a + pi * 2.f / float(n) / 2.f);
        line[1].rotate((i & 1) ? first : second, a);
        line[0].translate(center);
        line[1].translate(center);
        if (LineWalls::intersects(line[0].x, line[0].y, line[1].x, line[1].y, x1, y1, x2, y2))
            return true;
    }
    return false;
}
__declspec(noinline) bool star_inside(float x, float y, float cx, float cy, int n, float r1, float r2,
                                   float a) {
    BeamVertex line[2];
    const Pair point{x, y};
    BeamVertex center{cx, cy, 0.f};
    BeamVertex first{r1, 0.f, 0.f};
    BeamVertex second{r2, 0.f, 0.f};
    const int total = 2 * n;
    for (int i = 0; i < total; ++i) {
        line[0].rotate((i & 1) == 0 ? first : second, a);
        a = wrap(a + pi * 2.f / float(n) / 2.f);
        line[1].rotate((i & 1) ? first : second, a);
        line[0].translate(center);
        line[1].translate(center);
        if (LineWalls::intersects(line[0].x, line[0].y, line[1].x, line[1].y, point.x, point.y, cx, cy))
            return false;
    }
    return true;
}
__declspec(noinline) bool polygon_cross(float x1, float y1, float x2, float y2, int n, float cx, float cy,
                                   float r, float a) {
    return polygon_edges<false>(x1, y1, x2, y2, cx, cy, n, r, a);
}
__declspec(noinline) bool polygon_inside(float x, float y, float cx, float cy, int n, float r, float a) {
    return polygon_edges<true>(x, y, cx, cy, cx, cy, n, r, a);
}
void rotate_four_points(BeamVertex *out, const BeamVertex *source, float angle) {
    float sn = float(runtime_sin(angle));
    float cs = float(runtime_cos(angle));
    int count = 4;
    do {
        Pair v{cs * source->x - sn * source->y, cs * source->y + sn * source->x};
        out->x = v.x;
        out->y = v.y;
        ++source;
        ++out;
    } while (--count);
}

bool beam_overlaps_polygon(float x, float y, float width, float height, int n, float heading, float cx,
              float cy, float radius, float direction) {
    if (width / 2.f > axis_length(cx - x) && height / 2.f > axis_length(cy - y))
        return true;
    if (polygon_inside(x, y, cx, cy, n, radius, direction))
        return true;

    BeamVertex corners[4]{};
    corners[0].x = -width / 2.f;
    corners[0].y = -height / 2.f;
    corners[1].x = -width / 2.f;
    corners[1].y = height / 2.f;
    corners[2].x = width / 2.f;
    corners[2].y = height / 2.f;
    corners[3].x = width / 2.f;
    corners[3].y = -height / 2.f;
    if (heading != 0.f)
        rotate_four_points(corners, corners, heading);
    BeamVertex center{x, y, 0.f};
    corners[0].translate(center);
    corners[1].translate(center);
    corners[2].translate(center);
    corners[3].translate(center);
    if (polygon_cross(corners[0].x, corners[0].y, corners[1].x, corners[1].y, n, cx, cy, radius, direction))
        return true;
    if (polygon_cross(corners[1].x, corners[1].y, corners[2].x, corners[2].y, n, cx, cy, radius, direction))
        return true;
    if (polygon_cross(corners[2].x, corners[2].y, corners[3].x, corners[3].y, n, cx, cy, radius, direction))
        return true;
    return polygon_cross(corners[3].x, corners[3].y, corners[0].x, corners[0].y, n, cx, cy, radius, direction);
}

bool beam_overlaps_star(float x, float y, float width, float height, int n, float heading, float cx,
              float cy, float radius, float inner, float direction) {
    if (width / 2.f > axis_length(cx - x) && height / 2.f > axis_length(cy - y))
        return true;
    if (star_inside(x, y, cx, cy, n, radius, inner, direction))
        return true;

    BeamVertex corners[4]{};
    corners[0].x = -width / 2.f;
    corners[0].y = -height / 2.f;
    corners[1].x = -width / 2.f;
    corners[1].y = height / 2.f;
    corners[2].x = width / 2.f;
    corners[2].y = height / 2.f;
    corners[3].x = width / 2.f;
    corners[3].y = -height / 2.f;
    if (heading != 0.f)
        rotate_four_points(corners, corners, heading);
    BeamVertex center{x, y, 0.f};
    corners[0].translate(center);
    corners[1].translate(center);
    corners[2].translate(center);
    corners[3].translate(center);
    if (star_cross(corners[0].x, corners[0].y, corners[1].x, corners[1].y, n, cx, cy, radius, inner, direction))
        return true;
    if (star_cross(corners[1].x, corners[1].y, corners[2].x, corners[2].y, n, cx, cy, radius, inner, direction))
        return true;
    if (star_cross(corners[2].x, corners[2].y, corners[3].x, corners[3].y, n, cx, cy, radius, inner, direction))
        return true;
    return star_cross(corners[3].x, corners[3].y, corners[0].x, corners[0].y, n, cx, cy, radius, inner, direction);
}



}

int LaserLineInf::contact13(const Vec *center,float radius,float angle,int points,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 <= extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::beam_overlaps_polygon(sample.x,sample.y,step.x,step.y,points,heading,center->x,center->y,radius,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        if(hits==count)bits.phase=1; else divide_at_sections(marks,count);
    }
    return hits;
}

int LaserInfiniteInf::contact13(const Vec *center,float radius,float angle,int points,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 < extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::beam_overlaps_polygon(sample.x,sample.y,step.x,step.y,points,heading,center->x,center->y,radius,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        if(-148.f>=sample.x+32.f || sample.x-32.f>=148.f || 0.f>=sample.y+32.f || sample.y-32.f>=448.f)continue;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        divide_at_sections(marks,count);
    }
    return hits;
}

int LaserLineInf::contact16(const Vec *center,float a,float b,float angle,int points,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 <= extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::beam_overlaps_star(sample.x,sample.y,step.x,step.y,points,heading,center->x,center->y,a*a,b,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*reflected.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        if(hits==count)bits.phase=1; else divide_at_sections(marks,count);
    }
    return hits;
}

int LaserInfiniteInf::contact16(const Vec *center,float a,float b,float angle,int points,int,int budget) {
    if(budget && command_budget)return 0;
    constexpr float stride=16.f;
    unsigned char marks[512];clear_bytes(marks,0,sizeof(marks));
    Vec step{};motion_polar(step,heading,stride/2);
    Vec sample{location.x+step.x,location.y+step.y,0.f};
    step=step*2.f;
    int count=0,hits=0;
    for(float at=stride/2; count<512 && at+stride/2 < extent; at+=stride,++count,sample+=step) {
        if(!beam_sections::beam_overlaps_star(sample.x,sample.y,step.x,step.y,points,heading,center->x,center->y,a*a,b,angle))continue;
        marks[count]=1;++hits;++arena->view->removed;
        if(-148.f>=sample.x+32.f || sample.x-32.f>=148.f || 0.f>=sample.y+32.f || sample.y-32.f>=448.f)continue;
        int effect;
        if(appearance<=17 || appearance==34 || appearance==38)effect=212;
        else if(appearance<=31)effect=260;
        else if(appearance<=33)effect=284;
        else continue;
        auto *bank=arena->view->items; Handle id;
        bank->support_4cb960(&id,bank->number,effect+2*packet.variant,&sample,0.f,-1,0,nullptr);
    }
    if(hits) {
        divide_at_sections(marks,count);
    }
    return hits;
}
