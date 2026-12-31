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
int AuraOrinInf::update(){
    if(movement.pos.y < -60.f){
      scale.frames=10;scale.method=6;scale.first=1.f;scale.last=50.f;scale.current=1.f;reset_clock(scale.time);
      movement.pos=context->player->position;set_orin_heading(*this);
    }
    const float amount=scale.support_402c30();if(auto *o=animation->lookup(main_picture))o->stretch={amount,amount};
    movement.update();movement.advance();movement.speed+=.1f;base_radius=amount;
    if(auto *o=animation->lookup(main_picture))o->world=movement.pos;
    if(auto *o=animation->lookup(main_picture))o->set_rotation(movement.heading.value);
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
