inline void swap_pair(float& x,float& y){float q=x;x=y;y=q;}
__declspec(noinline) bool intersects(float x1, float y1, float x2, float y2, float x3, float y3, float x4,
                                     float y4) {
    float a = (x1 - x2) * (y3 - y1) + (y1 - y2) * (x1 - x3);
    float b = (x1 - x2) * (y4 - y1) + (y1 - y2) * (x1 - x4);
    if (a * b > 0.f) {
        return false;
    }
    if (a == 0 && b == 0) {
        if (x2 < x1) {
            swap_pair(x2, x1);
            swap_pair(y2, y1);
        }
        if (x4 < x3) {
            swap_pair(x4, x3);
            swap_pair(y4, y3);
        }
        return x1 <= x4 && y1 <= y4 && x3 <= x2 && y3 <= y2;
    }
    float c = (x3 - x4) * (y1 - y3) + (y3 - y4) * (x3 - x1);
    float d = (x3 - x4) * (y2 - y3) + (y3 - y4) * (x3 - x2);
    if (c * d > 0.f) {
        return false;
    }
    return true;
}
void turn_corners(Pair *dst, const Pair *src, float angle, unsigned n = 4) {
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
    Pair points[4];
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
bool any_corner(float x, float y, float w, float h, float heading, Pair *points) {
    Corners values;
    Pair *local = values.points;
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
constexpr EdgeIndices box_order[]={{0,1},{1,2},{2,3},{3,0}};

inline void rectangle_outline(Pair *p, float w, float h, float direction) {
    p[0] = {-w / 2.f, -h / 2.f};
    p[1] = {-w / 2.f, h / 2.f};
    p[2] = {w / 2.f, h / 2.f};
    p[3] = {w / 2.f, -h / 2.f};
    if (direction != 0.f)
        turn_corners(p, p, direction);
}

bool boxes_intersect(float x, float y, float w, float h, float heading, float px, float py, float pw, float ph,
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
            if (intersects(a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y))
                return true;
        }
    }
    return false;
}

static inline void set_orin_heading(AuraOrinInf &role){
    const float x=static_cast<BombPilot*>(role.context->player)->horizontal;
    const float side_angle=pi/180.f*6.f;
    role.movement.heading.value=Math::wrap(x<-.1f ? -pi/2.f-side_angle : x>.1f ? side_angle-pi/2.f : -pi/2.f);role.movement.speed=1.f;
}
int AuraOrinInf::activate(){
    main_picture.support_4cb3d0();Handle h;auto *bank=context->player->bank;create_at_layer(bank,&h,bank->number,{13,-1});main_picture=h;
    const int count=context->profile->read_bonus();scale.frames=10;scale.method=6;scale.first=1.f;scale.current=1.f;scale.last=float(count)*50.f/100.f;reset_clock(scale.time);
    movement.pos=context->player->position;set_orin_heading(*this);reset_clock(age);return 0;
}

static inline void set_field_extent(Manager* mgr,Handle h,float horizontal,float vertical){
    if(auto* sprite=mgr->lookup(h)){sprite->stretch.x=horizontal;sprite->stretch.y=vertical;}
}
static inline void set_field_origin(Manager* mgr,Handle h,const Vec& p){
    if(auto* sprite=mgr->lookup(h))sprite->world=p;
}
static inline void set_field_rotation(Manager* mgr,Handle h,float radians){
    if(auto* sprite=mgr->lookup(h))sprite->set_rotation(radians);
}
int AuraOrinInf::update(){
    if(movement.pos.y < -60.f){
      scale.frames=10;scale.method=6;scale.first=1.f;scale.last=50.f;scale.current=1.f;reset_clock(scale.time);
      movement.pos=context->player->position;
      const auto *pilot=static_cast<BombPilot*>(context->player);
      float direction;
      if(pilot->horizontal<-.1f)direction=-pi/2.f-pi/180.f*6.f;
      else if(pilot->horizontal>.1f)direction=pi/180.f*6.f-pi/2.f;
      else direction=-pi/2.f;
      movement.heading.value=Math::wrap(direction);movement.speed=1.f;
    }
    const float amount=scale.support_402c30();set_field_extent(animation,main_picture,amount,amount);
    movement.update();movement.advance();auto *manager=animation;movement.speed+=.1f;base_radius=amount;
    set_field_origin(manager,main_picture,movement.pos);
    set_field_rotation(manager,main_picture,movement.heading.value);
    age++;return 0;
}
int AuraOrinInf::point_contact(const Vec*p,float r){
 if(remaining){const float dx=p->x-center.x,dy=p->y-center.y,reach=r+current_radius;if(dx*dx+dy*dy<=reach*reach)return -2;}
 return intersects_aura_circle(movement.pos.x,movement.pos.y,2.f*base_radius,base_radius,0.f,p->x,p->y,r);
}
int AuraOrinInf::box_contact(const Vec*p,float heading,float height,float width){
 const float h=base_radius,w=h*2.f,y=movement.pos.y,x=movement.pos.x,py=p->y,px=p->x;
 return boxes_intersect(px,py,width,height,heading,x,y,w,h,0.f);
}

int AuraYachieInf::activate(){
    main_picture.support_4cb3d0();Handle h;auto *bank=context->player->bank;create_at_layer(bank,&h,bank->number,{13,-1});main_picture=h;
    const int count=context->profile->read_bonus();scale.frames=10;scale.method=4;scale.first=1.f;scale.current=1.f;scale.last=float(count)*88.f/100.f;reset_clock(scale.time);
    movement.pos=context->player->position;const auto *pilot=static_cast<BombPilot*>(context->player);
    const float &axis=pilot->horizontal;float theta;
    if(axis<-.1f)theta=-(pi/180.f)*7.f;else if(axis>.1f)theta=(pi/180.f)*7.f;else theta=0.f;
    lean.value=wrap(theta);movement.heading.value=wrap(lean.value);movement.speed=0.f;
    reset_clock(age);return 0;
}
int AuraYachieInf::update(){
    const auto *pilot=static_cast<BombPilot*>(context->player);
    if(pilot->horizontal<-.1f)lean=Angle(lean.value+(-(pi/180.f)*7.f-lean.value)*.1f);
    else if(pilot->horizontal>.1f)lean=Angle(lean.value+(pi/180.f*7.f-lean.value)*.1f);
    else lean=Angle(lean.value-lean.value*.1f);
    movement.pos=context->player->position;movement.heading.value=wrap(lean.value);
    const float size=scale.support_402c30();auto *manager=animation;
    set_field_origin(manager,main_picture,movement.pos);set_field_extent(manager,main_picture,size,size);
    float view=-pi/2.f;view+=lean.value;set_field_rotation(manager,main_picture,wrap(view));
    movement.update();movement.advance();base_radius=size;age++;return 0;
}

namespace FieldPolygon {
struct Vertex {
    float x, y, z;
    inline Vertex() : x(0), y(0), z(0) {}
    inline Vertex(float u, float v, float w) : x(u), y(v), z(w) {}
    inline void rotate(const Vertex &source, float heading) {
        float s = wave_sin(heading);
        float c = wave_cos(heading);
        x = c * source.x - s * source.y;
        y = s * source.x + c * source.y;
    }
    inline void translate(const Vertex &center) {
        x += center.x;
        y += center.y;
        z += center.z;
    }
};
template <bool Inside>
inline bool polygon_edges(float x1, float y1, float x2, float y2, float cx, float cy,
                          int count, float radius, float angle) {
    Vertex line[2];
    Vertex center{cx, cy, 0.f};
    Vertex axis{radius, 0.f, 0.f};
    for (int i = 0; i < count; ++i) {
        line[0].rotate(axis, angle);
        angle = Math::wrap(angle + pi * 2.f / float(count));
        line[1].rotate(axis, angle);
        line[0].translate(center);
        line[1].translate(center);
        if (::intersects(line[0].x, line[0].y, line[1].x, line[1].y, x1, y1, x2, y2))
            return !Inside;
    }
    return Inside;
}
__declspec(noinline) float radial_length(float v) {return float(runtime_sqrt(double(v)));}
__declspec(noinline) bool support_4d2a10(float x, float y, float cx, float cy, int n, float r, float a) {
    return polygon_edges<true>(x, y, cx, cy, cx, cy, n, r, a);
}

}


namespace FieldPolygon {
inline bool touches_circle(float x,float y,float radius,float cx,int n,float cy,float extent,float angle){
    float dx=x-cx,dy=y-cy;
    if(dx*dx+dy*dy<=radius*radius)return true;
    Vertex to_center{cx-x,cy-y,0.f};
    const float length=square_root(to_center.x*to_center.x+to_center.y*to_center.y+to_center.z*to_center.z);
    if(!(absolute_value(length)<.01f)){to_center.x/=length;to_center.y/=length;}
    const Pair closest{to_center.x*radius,to_center.y*radius};
    return support_4d2a10(x+closest.x,y+closest.y,cx,cy,n,extent,angle);
}
}
int AuraYachieInf::point_contact(const Vec*point,float reach){
    float angle=-pi/2.f;angle+=lean.value;angle=Math::wrap(angle);
    const float extent=base_radius,cy=movement.pos.y,cx=movement.pos.x,px=point->x,py=point->y;
    return FieldPolygon::touches_circle(px,py,reach,cx,6,cy,extent,angle);
}

namespace FieldPolygon {
void rotate_four_points(Vertex *out, const Vertex *source, float angle) {
    float sn = wave_sin(angle);
    float cs = wave_cos(angle);
    int count = 4;
    do {
        Pair v{cs * source->x - sn * source->y, cs * source->y + sn * source->x};
        out->x = v.x;
        out->y = v.y;
        ++source;
        ++out;
    } while (--count);
}

bool edge_crosses(float x,float y,float u,float v,int n,float cx,float cy,float radius,float heading) {
    return polygon_edges<false>(x,y,u,v,cx,cy,n,radius,heading);
}
bool touches_box(float x, float y, float width, float height, int n, float heading, float cx,
              float cy, float radius, float direction) {
    if (width / 2.f > absolute_value(cx - x) && height / 2.f > absolute_value(cy - y))
        return true;
    if (support_4d2a10(x, y, cx, cy, n, radius, direction))
        return true;

    Vertex corners[4]{};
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
    Vertex center{x, y, 0.f};
    corners[0].translate(center);
    corners[1].translate(center);
    corners[2].translate(center);
    corners[3].translate(center);
    if (edge_crosses(corners[0].x, corners[0].y, corners[1].x, corners[1].y, n, cx, cy, radius, direction))
        return true;
    if (edge_crosses(corners[1].x, corners[1].y, corners[2].x, corners[2].y, n, cx, cy, radius, direction))
        return true;
    if (edge_crosses(corners[2].x, corners[2].y, corners[3].x, corners[3].y, n, cx, cy, radius, direction))
        return true;
    return edge_crosses(corners[3].x, corners[3].y, corners[0].x, corners[0].y, n, cx, cy, radius, direction);
}


}
int AuraYachieInf::box_contact(const Vec *point, float heading, float height, float width) {
    float direction = -pi / 2.f;
    direction += lean.value;
    direction = Math::wrap(direction);
    float r = base_radius, cy = movement.pos.y, cx = movement.pos.x;
    float px = point->x, py = point->y;
    return FieldPolygon::touches_box(px, py, width, height, 6, heading, cx, cy, r, direction);
}


template<int Script, int Reach, int N>
inline int activate_companions(AuraInf& role,CompanionField<N>& field){
 Handle result;
 auto spawn=[&](Handle& current){current.support_4cb3d0();auto*bank=role.context->player->bank;create_at_layer(bank,&result,bank->number,{Script,-1});current=result;};
 spawn(role.main_picture);spawn(field.satellites[0]);spawn(field.satellites[1]);
 const int power=role.context->profile->read_bonus();
 field.scale.frames=10;field.scale.method=4;field.scale.first=1.f;field.scale.current=1.f;field.scale.last=float(power)*float(Reach)/100.f;reset_clock(field.scale.time);
 role.movement.pos=role.context->player->position;const float& x=static_cast<BombPilot*>(role.context->player)->horizontal;
 float a;if(x<-.1f)a=-(pi/180.f)*7.f;else if(x>.1f)a=(pi/180.f)*7.f;else a=0.f;
 field.direction.value=wrap(a);role.movement.heading.value=wrap(field.direction.value);
 role.movement.speed=0.f;reset_clock(role.age);return 0;
}
int AuraMamizouInf::activate(){return activate_companions<10,28>(*this,field);}
int AuraPL15Inf::activate(){return activate_companions<11,48>(*this,field);}

inline Pair rotate_aura_visual(float x,float y,float angle) {
    const float sn=float(runtime_sin(double(angle))),cs=float(runtime_cos(double(angle)));
    return {cs*x-sn*(-y),sn*x-cs*y};
}

int AuraMamizouInf::update() {
    constexpr float pi=3.1415927410125732f;
    if(static_cast<BombPilot*>(context->player)->horizontal<-.1f) {
        field.direction=Angle(field.direction.value+(-(pi/180.f)*7.f-field.direction.value)*.1f);
    } else if(static_cast<BombPilot*>(context->player)->horizontal>.1f) {
        field.direction=Angle(field.direction.value+(pi/180.f*7.f-field.direction.value)*.1f);
    } else {
        float current=field.direction.value;
        field.direction=Angle(current+(-current)*.1f);
    }
    movement.pos=context->player->position;
    movement.heading.value=wrap(field.direction.value);
    float scale=field.scale.support_402c30();
    { Pair v=rotate_aura_visual(0.f,96.f,field.direction.value);field.centers[0].x=v.x;field.centers[0].y=v.y; }
    { Pair v=rotate_aura_visual(64.f,64.f,field.direction.value);field.centers[1].x=v.x;field.centers[1].y=v.y; }
    { Pair v=rotate_aura_visual(-64.f,64.f,field.direction.value);field.centers[2].x=v.x;field.centers[2].y=v.y; }
    for(auto &point:field.centers)point+=movement.pos;
    if(auto *o=animation->lookup(main_picture))o->world=field.centers[0];
    if(auto *o=animation->lookup(field.satellites[0]))o->world=field.centers[1];
    if(auto *o=animation->lookup(field.satellites[1]))o->world=field.centers[2];
    if(auto *o=animation->lookup(main_picture)){o->stretch.x=scale;o->stretch.y=scale;}
    if(auto *o=animation->lookup(field.satellites[0])){o->stretch.x=scale*.6f;o->stretch.y=scale*.6f;}
    if(auto *o=animation->lookup(field.satellites[1])){o->stretch.x=scale*.6f;o->stretch.y=scale*.6f;}
    movement.update();movement.advance();
    field.radius=scale;
    age++;
    return 0;
}

int AuraPL15Inf::update() {
    constexpr float pi=3.1415927410125732f;
    const float steering=static_cast<BombPilot*>(context->player)->horizontal;
    if(steering<-.1f) {
        field.direction=Angle(field.direction.value+(-(pi/180.f)*20.f-field.direction.value)*.1f);
    } else if(steering>.1f) {
        field.direction=Angle(field.direction.value+(pi/180.f*20.f-field.direction.value)*.1f);
    } else {
        float current=field.direction.value;
        current-=current*.1f;
        field.direction=Angle(current);
    }
    {
        Pair rotated=rotate_aura_visual(0.f,128.f,field.direction.value);
        Vec offset{rotated.x,rotated.y,0.f};
        movement.pos=context->player->position;
        movement.pos+=offset;
    }
    movement.heading.value=wrap(field.direction.value);
    movement.update();
    movement.advance();
    {
        Pair rotated=rotate_aura_visual(96.f,40.f,field.direction.value);
        Vec offset{rotated.x,rotated.y,0.f};
        field.centers[0]=context->player->position+offset;
    }
    {
        Pair rotated=rotate_aura_visual(-96.f,40.f,field.direction.value);
        Vec offset{rotated.x,rotated.y,0.f};
        field.centers[1]=context->player->position+offset;
    }
    float scale=field.scale.support_402c30();
    if(auto *o=animation->lookup(main_picture))o->world=movement.pos;
    auto *manager=animation;
    if(auto *o=manager->lookup(main_picture)){o->stretch.x=scale;o->stretch.y=1.f;}
    if(auto *o=manager->lookup(field.satellites[0]))o->world=field.centers[0];
    if(auto *o=manager->lookup(field.satellites[0])){o->stretch.x=scale;o->stretch.y=1.f;}
    if(auto *o=manager->lookup(field.satellites[1]))o->world=field.centers[1];
    if(auto *o=manager->lookup(field.satellites[1])){o->stretch.x=scale;o->stretch.y=1.f;}
    field.radius=scale;
    age++;
    return 0;
}

int AuraMarisaInf::point_contact(const Vec* point,float) {
    return float(runtime_abs(double(point->x-movement.pos.x)))<base_radius;
}
int AuraMarisaInf::box_contact(const Vec* p,float h,float height,float width){
    const float edge=base_radius*2.f,cx=movement.pos.x;
    return boxes_intersect(p->x,p->y,width,height,h,cx,224.f,edge,448.f,0.f);
}
int AuraMarisaInf::activate(){
    main_picture.support_4cb3d0();Handle h;auto*bank=context->player->bank;create_at_layer(bank,&h,bank->number,{15,-1});main_picture=h;
    scale.frames=20;scale.method=4;scale.first=1.f;int count=context->profile->read_bonus();
    scale.last=float(count)*14.f/100.f;reset_clock(scale.time);
    movement.pos=context->player->position;movement.pos.y=0.f;base_radius=1.f;return 0;
}
int AuraMarisaInf::update(){
    const float amount=scale.support_402c30();set_field_extent(animation,main_picture,amount,1.f);
    movement.pos=context->player->position;movement.pos.y=0.f;set_field_origin(animation,main_picture,movement.pos);
    base_radius=amount;age++;return 0;
}

inline bool discs_touch(const Vec& first,const Vec& second,float first_radius,float second_radius) {
 const float dx=first.x-second.x,dy=first.y-second.y,reach=first_radius+second_radius;
 return dx*dx+dy*dy<=reach*reach;
}
int AuraMamizouInf::point_contact(const Vec* p,float r) {
 for(const Vec& center:field.centers) if(discs_touch(*p,center,field.radius,r)) return 1;
 return 0;
}
int AuraPL15Inf::point_contact(const Vec* p,float r) {
 if(discs_touch(movement.pos,*p,field.radius,r))return 1;
 for(const Vec& wing:field.centers) if(discs_touch(wing,*p,field.radius,r))return 1;
 return 0;
}
int AuraMamizouInf::box_contact(const Vec*p,float angle,float height,float width) {
 const float r=field.radius;return boxes_intersect(p->x,p->y,width,height,angle,movement.pos.x,movement.pos.y,r*4.f,r,movement.heading.value);
}
int AuraPL15Inf::box_contact(const Vec*p,float angle,float height,float width) {
 if(intersects_aura_circle(p->x,p->y,width,height,angle,movement.pos.x,movement.pos.y,field.radius))return 1;
 for(const Vec& wing:field.centers) if(intersects_aura_circle(p->x,p->y,width,height,angle,wing.x,wing.y,field.radius))return 1;
 return 0;
}

int AuraPL16Inf::box_contact(const Vec*p,float heading,float height,float width){
 const float r=base_radius,y=movement.pos.y,x=movement.pos.x,py=p->y,px=p->x;
 return intersects_aura_circle(px,py,width,height,heading,x,y,r);
}
int AuraPL16Inf::activate(){
 main_picture.support_4cb3d0();Handle next;auto*bank=context->player->bank;create_at_layer(bank,&next,bank->number,{10,-1});main_picture=next;
 const int strength=context->profile->read_bonus();scale.frames=10;scale.method=4;scale.first=1.f;scale.current=1.f;scale.last=float(strength)*56.f/100.f;
 reset_clock(scale.time);movement.pos=context->player->position;movement.speed=0.f;reset_clock(age);return 0;
}
int AuraPL16Inf::update(){
 const float reach=scale.support_402c30();
 auto* source=context->player;auto*manager=animation;Vec& current=movement.pos;current=source->position;
 if(auto* sprite=manager->lookup(main_picture))sprite->world=current;if(auto* sprite=animation->lookup(main_picture)){sprite->stretch.x=reach;sprite->stretch.y=1.f;}
 movement.update();movement.advance();base_radius=reach;
 if(age.every(7)){unsigned token;context->actors->create_circle(&token,&movement.pos,reach,0.f,1,4);}
 age++;return 0;
}

int AuraOrinInf::update_auxiliary(){
    if(remaining>0){
        const float size=pulse.support_402c30();
        set_field_extent(animation,satellite,size,size);
        Manager *manager=animation;
        current_radius=size;
        set_field_origin(manager,satellite,center);
        --remaining;
    }
    return 0;
}

__declspec(noinline) bool box_on_ellipse(float x, float y, float width, float height, float heading, float cx,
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
            if (size.x / 2.f > absolute_value(sample.x - center.x) &&
                size.y / 2.f > absolute_value(sample.y - center.y))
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

static inline void start_field_scale(FloatLine& f,int duration,float target){
    f.frames=duration;f.method=4;f.first=1.f;f.current=1.f;f.last=target;reset_clock(f.time);
}
template<int Degrees> static inline float field_direction(const BombPilot& pilot){
    if(pilot.horizontal<-.1f)return -(pi/180.f)*Degrees;
    if(pilot.horizontal>.1f)return (pi/180.f)*Degrees;
    return 0.f;
}
static inline void replace_role_picture(AuraInf& role,int script){
    role.main_picture.support_4cb3d0();auto*bank=role.context->player->bank;Handle h;create_at_layer(bank,&h,bank->number,{script,-1});role.main_picture=h;
}
int AuraPL17Inf::activate(){
    replace_role_picture(*this,12);start_field_scale(scale,30,float(context->profile->read_bonus())*120.f/100.f);
    
    movement.pos=context->player->position;
    bearing.value=wrap(field_direction<14>(*static_cast<BombPilot*>(context->player)));
    movement.heading.value=wrap(bearing.value);movement.speed=0.f;reset_clock(age);
return 0;
}
int AuraSakiInf::activate(){
    replace_role_picture(*this,14);start_field_scale(height,10,float(context->profile->read_bonus())*32.f/100.f);
    start_field_scale(width,10,float(context->profile->read_bonus())*96.f/100.f);
    
    movement.pos=context->player->position;
    bearing.value=wrap(field_direction<7>(*static_cast<BombPilot*>(context->player)));
    movement.heading.value=wrap(bearing.value);movement.speed=0.f;reset_clock(age);
return 0;
}
inline void Manager::set_world(Handle h,const Vec& p){if(auto* sprite=lookup(h))sprite->world=p;}
inline void Manager::set_stretch(Handle h,float x,float y){if(auto* sprite=lookup(h)){sprite->stretch.x=x;sprite->stretch.y=y;}}
inline void Manager::rotate(Handle h,float angle){if(auto* sprite=lookup(h))sprite->set_rotation(angle);}
int AuraPL17Inf::update(){
    
    auto*pilot=static_cast<BombPilot*>(context->player);
    if(pilot->horizontal<-.1f)bearing+=(-(pi/180.f)*14.f-bearing.value)*.1f;
    else if(pilot->horizontal>.1f)bearing+=(pi/180.f*14.f-bearing.value)*.1f;
    else bearing-=bearing.value*.1f;
    {
    const float rotation=bearing.value;float sn=float(runtime_sin(double(rotation))),cs=float(runtime_cos(double(rotation)));
    Vec shift{cs*0.f-sn*(48.f),sn*0.f+cs*(48.f),0.f};
    movement.pos=context->player->position;movement.pos+=shift;
    }
    movement.heading=(bearing.value);

    const float w=scale.support_402c30();animation->set_world(main_picture,movement.pos);animation->set_stretch(main_picture,w,1.f);animation->rotate(main_picture,bearing.value);movement.update();movement.advance();radius=w;age++;return 0;
}
int AuraSakiInf::update(){
    
    auto*pilot=static_cast<BombPilot*>(context->player);
    if(pilot->horizontal<-.1f)bearing+=(-(pi/180.f)*7.f-bearing.value)*.1f;
    else if(pilot->horizontal>.1f)bearing+=(pi/180.f*7.f-bearing.value)*.1f;
    else bearing=bearing.value-bearing.value*.1f;
    {
    const float rotation=bearing.value;float sn=float(runtime_sin(double(rotation))),cs=float(runtime_cos(double(rotation)));
    Vec shift{cs*0.f-sn*(-32.f),sn*0.f+cs*(-32.f),0.f};
    movement.pos=context->player->position;movement.pos+=shift;
    }
    movement.heading=(bearing.value);

    const float w=width.support_402c30(),h=height.support_402c30();
    auto* first=animation->lookup(main_picture);auto*m=animation;if(first)first->world=movement.pos;m->set_stretch(main_picture,w,1.f);
    if(auto*obj=m->lookup(main_picture)){obj->secondary.x=h;obj->secondary.y=1.f;}
    m->rotate(main_picture,bearing.value);movement.update();movement.advance();actual_width=w;actual_height=h;age++;return 0;
}
int AuraPL17Inf::point_contact(const Vec*p,float r){
    const float y=movement.pos.y,x=movement.pos.x;float dy=y-p->y,dx=x-p->x;float reach=radius+r;return dx*dx+dy*dy<=reach*reach;
}
int AuraPL17Inf::box_contact(const Vec*p,float h,float ht,float w){
    const float r=radius,y=movement.pos.y,x=movement.pos.x,py=p->y,px=p->x;return intersects_aura_circle(px,py,w,ht,h,x,y,r);
}
int AuraSakiInf::point_contact(const Vec*p,float r){return overlaps_ellipse(p->x,p->y,r,movement.pos.x,movement.pos.y,actual_height,actual_width,bearing.value);}
int AuraSakiInf::box_contact(const Vec*p,float h,float ht,float w){return box_on_ellipse(p->x,p->y,w,ht,h,movement.pos.x,movement.pos.y,actual_height,actual_width,bearing.value);}
