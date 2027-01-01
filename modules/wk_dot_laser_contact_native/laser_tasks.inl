
#include "role_graphics.h"
inline int LaserInf::draw_lasers() {
    auto *renderer=animation;
    renderer->pool=side;
    auto *n=active.begin();
    const int camera=side+5;
    if(renderer->cached!=camera){
        field_select_camera(0,side);
        if(role_view::role_graphics.field28){
            animation->flush_vertices();
            role_view::role_graphics.field28=0;
            role_view::role_graphics.device->SetRenderState(28,0);
        }
        renderer->cached=camera;
    }
    for(;n;n=active.advance()){
        auto *item=static_cast<Laser *>(n->object);
        if(item->state!=1)item->draw();
    }
    active.finish();return 1;
}
inline void release_field_laser(Laser *obj) {
    obj->~LaserDataInf();acquire(allocation_guard);release_actor_record(obj);leave(&allocation_guard);
}
inline void LaserDataInf::advance_on(LaserInf &owner) {
    if(bits.sleeping) {suspend(1);return;}
    if(step()) {
        detach();owner.detach(this);this->~LaserDataInf();
        acquire(allocation_guard);release_actor_record(this);leave(&allocation_guard);
    }else{age++;bits.contacted=1;}
}
int LaserInf::update_lasers() {
    animation->pool=side;
    for(auto *n=active.begin();n;n=active.advance()){
        Laser *obj=n->object;
        if (obj->bits.phase) {
            ++obj->bits.phase;
            if (obj->bits.phase>=2){obj->detach();obj->link.detach();--count;release_field_laser(obj);continue;}
        }
        if(obj->state==1) {
            obj->detach();obj->link.detach();--count;release_field_laser(obj);
        } else obj->advance_on(*this);
    }
    active.finish();return 1;
}
extern "C" __declspec(dllexport) int __cdecl draw_field_lasers(LaserInf *list) {
    if(pause_state->flags & 4)return 1;
    auto *renderer=animation;
    renderer->pool=list->side;
    auto *n=list->active.begin();
    const int camera=list->side+5;
    if(renderer->cached!=camera){
        field_select_camera(0,list->side);
        if(role_view::role_graphics.field28){
            animation->flush_vertices();
            role_view::role_graphics.field28=0;
            role_view::role_graphics.device->SetRenderState(28,0);
        }
        renderer->cached=camera;
    }
    for(;n;n=list->active.advance()){
        auto *item=static_cast<Laser *>(n->object);
        if(item->state!=1)item->draw();
    }
    list->active.finish();return 1;
}
extern "C" __declspec(dllexport) int __cdecl update_field_lasers(LaserInf *list) {
    const auto flags=pause_state->flags;
    if(((flags|(flags>>2))&1) || (flags&0x800))return 1;
    if(flags&2){float saved=game_speed.rate;game_speed.rate=0.f;
        const int out=list->update_lasers();game_speed.rate=saved;return out;}
    return list->update_lasers();
}
static_assert(__builtin_offsetof(LaserInf,side)==0x60 && __builtin_offsetof(Laser,age)==0x24);

inline void LaserInf::register_tasks() {
 auto *step=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&update_field_lasers));
 step->flags &=~2u;step->argument=this;FieldJobs::Chain::insert_update(step,36);update_task=step;
 auto *draw=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&draw_field_lasers));
 draw->flags &=~2u;draw->argument=this;FieldJobs::Chain::insert_draw(draw,39);draw_task=draw;
}
void LaserInf::detach(Laser *obj) {
    obj->link.detach();
    --count;
}

int LaserInf::create(int type,void *parameters) {
    if (count>=512) return 0;
    serial=int(unsigned(serial)+1u);
    if (serial<0x10000) serial=0x10000;
    enum class Family:unsigned {Line,Infinite,Curve,Beam};
    Laser *created;
    switch(static_cast<Family>(type)) {
    case Family::Line: created=field_new_line(this); break;
    case Family::Infinite: created=field_laser_pool->infinite(field_infinite_label); break;
    case Family::Beam: created=field_laser_pool->beam(field_beam_label); break;
    case Family::Curve: created=field_laser_pool->curve(field_curve_label); break;
    default: goto done;
    }
    if(!created)return 0;
    created->serial=serial;
    if(created->initialize(parameters)<0)return 0;
    attach(created);
 done: return serial;
}

class LaserVisual: public Object {
public: const Entry &sprite(Manager *m) const {return m->resources[other_file]->entries[index];}
    void size_for_laser(float width,float length) {
        const int file=other_file,sprite_index=index;
        Manager *const manager=animation;
        stretch.x=width/manager->resources[file]->entries[sprite_index].w;
        size_dirty=1;stretch.y=length/manager->resources[file]->entries[sprite_index].h;
    }
    void pose_and_draw(const Vec& origin,float angle){
        memcpy(&pos,&origin,sizeof(origin));
        const float orientation=wrap(pi/2.f+angle);
        Manager &renderer=*animation;
        set_rotation(orientation);
        renderer.render_object(this);
    }
    void draw_at(const Vec& origin){
        memcpy(&pos,&origin,sizeof(origin));
        animation->render_object(this);
    }
    ~LaserVisual(){release_vm_storage();}
};
static_assert(sizeof(LaserVisual)==0x634);
struct ReflectedLine {
    Vec origin;float bearing,target_length,seed_speed,travel_limit,length,width,delta;
    int begin,period,repeat;unsigned flags;
    std::array<FieldDirective,24> motion_program;
    int group,notice,script;
};
static_assert(sizeof(ReflectedLine)==0x464 && __builtin_offsetof(ReflectedLine,notice)==0x45c);
class LaserLineInf : public LaserDataInf {
    ReflectedLine reflected;LaserVisual head,middle,tail;
    void spawn_from_wall(const Vec &tip,float x1,float y1,float x2,float y2,bool vertical);
    template<int index,unsigned long long bit> int apply_acceleration();
public: void update() override; int accelerate() override; int accelerate_alternate() override; int advance_field_motion() override; int refresh_contact(LaserHitbox*) override; int step() override; int draw() override; int detach() override {return 0;} int reflect_at_field_edges() override; int turn_in_steps() override; ~LaserLineInf() override = default;
};
class LaserInfiniteInf : public LaserDataInf {
    InfiniteFieldLaser packet;unsigned pose_phase;LaserVisual near_end,far_end;
public: void place(const Vec& p) override{LaserDataInf::place(p);packet.position=location;}
    int initialize(void*) override; void update() override; int advance_field_motion() override; int refresh_contact(LaserHitbox*) override; int draw() override; int step() override; int detach() override {return 0;}
    ~LaserInfiniteInf() override = default;
};
class LaserBeamInf : public LaserDataInf {
    unsigned char previsual[0xce8-0x888];LaserVisual axis;unsigned char long_state[0x2320-0xce8-0x634];
public: ~LaserBeamInf() override = default;
};
static_assert(sizeof(LaserBeamInf)==0x2320 && sizeof(LaserInfiniteInf)==0x1978 && sizeof(LaserLineInf)==0x1f88);

#include "curve_pool.h"
class LaserCurveInf : public LaserDataInf {
    unsigned char previsual[0xcf4-0x888];LaserVisual first,last;
    unsigned char before_buffers[0x1968-0x195c];void *positions,*indices;CurveSample* samples;
    unsigned char curve_state[0x19b0-0x1974];
public:
    ~LaserCurveInf() override{
        for(auto *p=samples;p;){auto *next=p->next;curve_allocator->return_sample(p);p=next;}
        samples=nullptr;
        if(void *p=indices){acquire(allocation_guard);release(p);leave(&allocation_guard);indices=nullptr;}
        if(void *p=positions){acquire(allocation_guard);release(p);leave(&allocation_guard);positions=nullptr;}
    }
};
static_assert(sizeof(LaserCurveInf)==0x19b0);
// Actual complete member teardown is exercised independently of the render/update slots.
extern "C" __declspec(dllexport) void retire_line_visuals(LaserLineInf* p){p->LaserLineInf::~LaserLineInf();}
extern "C" __declspec(dllexport) void retire_infinite_visuals(LaserInfiniteInf* p){p->LaserInfiniteInf::~LaserInfiniteInf();}
extern "C" __declspec(dllexport) void retire_beam_visuals(LaserBeamInf* p){p->LaserBeamInf::~LaserBeamInf();}

#include <new>
extern "C" __declspec(dllexport) LaserDataInf* start_laser_representation(void *storage,int mode){
    switch(mode){
        case 0:return ::new(storage) LaserDataInf;
        case 1:return ::new(storage) LaserLineInf;
        case 2:return ::new(storage) LaserInfiniteInf;
        case 3:return ::new(storage) LaserBeamInf;
        case 4:return ::new(storage) LaserCurveInf;
        default:return nullptr;
    }
}

extern "C" {
    Bank *__stdcall field_load_animation_bank(int group,const char *name);
    void __cdecl role_log_error(void *sink,const char *description,...);
    extern char field_log_channel;
    extern const char field_missing_animation_message[];
}
void LaserInf::reset_round() {
    for(Node *n=active.begin();n;n=active.advance()){
        n->object->LaserDataInf::detach();
        if(auto *object=n->object){
            object->~LaserDataInf();acquire_laser_storage(allocation_guard);
            ::operator delete(object);leave(&allocation_guard);
        }
    }
    active.finish();count=0;
}
LaserInf::~LaserInf(){
    FieldJobs::field_chain_manager->remove_guarded(update_task);
    FieldJobs::field_chain_manager->remove_guarded(draw_task);
    reset_round();
}
inline int LaserInf::enter_field(int seat) {
    images=field_load_animation_bank(7,"bullet.anm");
    if(!images){role_log_error(&field_log_channel,field_missing_animation_message);return -1;}
    register_tasks();
    drop_sides[seat].lasers=this;side=seat;field_side=&drop_sides[seat];
    active.reset_for(this);
    return 0;
}
static_assert(sizeof(TaskInf)==16 && __builtin_offsetof(LaserInf,images)==0x58 &&
              __builtin_offsetof(LaserInf,side)==0x60 && __builtin_offsetof(LaserInf,field_side)==0x64);
extern "C" __declspec(dllexport) LaserInf *construct_field_laser_manager(void *space) { return ::new(space) LaserInf; }

extern "C" { extern const char field_manager_origin[]; }
LaserInf* __fastcall LaserInf::create_field(int seat) {
    auto *field=field_laser_pool->allocate_manager(field_manager_origin);
    if(!field)return nullptr;
    if(field->enter_field(seat)<0) {
        field_laser_pool->remove_manager(field);return nullptr;
    }
    return field;
}

inline TaskInf::TaskInf(FieldOwner){task_flags=0;task_flags|=2u;update_task=nullptr;draw_task=nullptr;}

LaserInf::LaserInf():TaskInf(FieldOwner{}),count(0),serial(0x10000),position(0,0,0),dimensions(0,0,0),images(nullptr),grid_y(0),side(0),field_side(nullptr) {}

LaserInf *LaserPool::allocate_manager(const char *) {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<LaserInf> pool(&resource);
    return pool.new_object<LaserInf>();
}
void LaserPool::remove_manager(LaserInf* field){
    if(field){field->~LaserInf();ScopedLock lock(allocation_guard);::operator delete(field);}
}

namespace LineWalls {
inline float absolute_value(float x){return x<0.f?-x:x;}
__declspec(noinline) bool intersects(float x1, float y1, float x2, float y2, float x3, float y3, float x4,
                                     float y4) {
    float a = (x1 - x2) * (y3 - y1) + (y1 - y2) * (x1 - x3);
    float b = (x1 - x2) * (y4 - y1) + (y1 - y2) * (x1 - x4);
    if (a * b > 0.f) {
        return false;
    }
    if (a == 0 && b == 0) {
        if (x2 < x1) {
            std::swap(x2, x1);
            std::swap(y2, y1);
        }
        if (x4 < x3) {
            std::swap(x4, x3);
            std::swap(y4, y3);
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

inline int describe_line(float *slope, float *intercept, float x, float y, float ex, float ey) {
    if (absolute_value(ex - x) < 0.01f) {
        *slope = 0;
        *intercept = x;
        return 1;
    }
    *slope = (ey - y) / (ex - x);
    *intercept = y - (ey - y) * x / (ex - x);
    return 0;
}
__declspec(noinline) int crossing(float *ox, float *oy, float x1, float y1, float x2, float y2, float x3,
                                  float y3, float x4, float y4) {
    if (!intersects(x1, y1, x2, y2, x3, y3, x4, y4)) {
        return 0;
    }
    float a, b, c, d;
    int v1 = describe_line(&a, &b, x1, y1, x2, y2);
    int v2 = describe_line(&c, &d, x3, y3, x4, y4);
    if (!v1) {
        if (!v2) {
            *ox = (d - b) / (a - c);
            *oy = (d - b) * a / (a - c) + b;
        } else {
            *ox = x3;
            *oy = a * x3 + b;
        }
    } else if (!v2) {
        *ox = x1;
        *oy = c * x1 + d;
    } else if (absolute_value(x1 - x3) < 0.001f) {
        *ox = x1;
        *oy = y1;
    } else {
        return 0;
    }
    return 1;
}

}

inline void LaserLineInf::spawn_from_wall(const Vec &tip,float x1,float y1,float x2,float y2,bool vertical){
    LineWalls::crossing(&reflected.origin.x,&reflected.origin.y,x1,y1,x2,y2,tip.x,tip.y,location.x,location.y);
    reflected.origin.z=0.f;
    reflected.bearing=vertical ? wrap(-heading-pi) : -heading;
    reflected.width=command.select(4)->travel_value;
    reflected.period=0;
    arena->lasers->create_from(false,reflected);
}
int LaserLineInf::reflect_at_field_edges() {
    Vec tip{};motion_polar(tip,heading,extent);
    tip.x+=location.x;tip.y+=location.y;tip.z=0;
    constexpr float xmin=-296.f/2,xmax=296.f/2,bottom=448.f;
    if(tip.x>xmin && tip.x<xmax && tip.y>0 && tip.y<bottom)return 0;
    bool used=false;
    if((command.select(4)->wall_flags&1) && tip.y<0.f){
        if(!(command.select(4)->wall_flags&16))spawn_from_wall(tip,-256,0,256,0,false);
        used=true;
    }
    if((command.select(4)->wall_flags&2) && tip.y>bottom){
        if(!(command.select(4)->wall_flags&16))spawn_from_wall(tip,-256,bottom,256,bottom,false);
        used=true;
    }
    if((command.select(4)->wall_flags&4) && tip.x<xmin){
        if(!(command.select(4)->wall_flags&16))spawn_from_wall(tip,xmin,-192,xmin,bottom+192,true);
        used=true;
    }
    if((command.select(4)->wall_flags&8) && tip.x>xmax){
        if(!(command.select(4)->wall_flags&16))spawn_from_wall(tip,xmax,-192,xmax,bottom+192,true);
        used=true;
    }
    if(!used)return 0;
    enabled_commands.clear(1ull<<6);
    if(reflected.notice>=0)notice.enqueue(reflected.notice,0);
    return 1;
}

int LaserLineInf::turn_in_steps(){
    float speed;
    if(command.select(3)->clock.current>=command.select(3)->life){
        if(reflected.notice>=0)notice.enqueue(reflected.notice,0);
        ++command.select(3)->wall_flags;
        heading+=command.select(3)->from.x;
        speed=pace=command.select(3)->travel_value;
        command.select(3)->clock.assign(0);
        if(command.select(3)->wall_flags>=command.select(3)->phase){
            motion_polar(velocity,heading,speed);
            enabled_commands.clear(1ull<<4);return 1;
        }
    }else{
        speed=pace-(command.select(3)->clock.fraction*pace)/float(command.select(3)->life);
    }
    motion_polar(velocity,heading,speed);
    command.select(3)->clock++;
    return 0;
}

int LaserLineInf::step(){
    if(advance_field_motion())return 1;
    suspend(0);
    head.size_for_laser(beam_width,extent);
    head.advance();
    if(end_only==0.f)middle.advance();
    tail.advance();display_clock++;
    field&=~32u;
    return 0;
}
int LaserLineInf::draw(){
    head.pose_and_draw(location,heading);
    motion_polar(tail.pos,heading,extent);
    tail.pos.z=0.f;tail.pos.x+=location.x;tail.pos.y+=location.y;
    animation->render_object(&tail);
    if(end_only==0.f){
        middle.draw_at(location);
    }
    return 0;
}

int LaserLineInf::refresh_contact(LaserHitbox *out){
    field|=0x40;
    auto *box=static_cast<LaserHitbox *>(storage);
    box->flags &= ~8u;
    if((state!=4 && state!=2) || !(extent>16.f) || !(beam_width>3.f)) return 0;
    Vec middle{};motion_polar(middle,heading,extent/2.f);
    const float padding_width=beam_width<32.f ? beam_width*.5f : beam_width-(beam_width+16.f)/2;
    const float reach=(reflected.flags&2) ? extent : extent*4.f/5.f;
    box->center=middle+location;
    box->heading=heading;box->previous_heading=heading;
    box->flags=(box->flags&~3u)|12u;box->pace=pace;
    box->reach=reach;box->width=padding_width;
    if(out)*out=*box;
    return 1;
}

static_assert(__builtin_offsetof(ReflectedLine,flags)==0x34);

int LaserLineInf::advance_field_motion(){
    if(field&32u)return 0;
    field=(field&~64u)|32u;
    int completed;
    do {
        update();
        if(!enabled_commands.get())break;
        completed=0;
        if(enabled_commands.get()&1)completed+=reserved21();
        if(enabled_commands.get()&4)completed+=accelerate();
        if(enabled_commands.get()&(1ull<<21))completed+=accelerate_alternate();
        if(enabled_commands.get()&8)completed+=reserved24();
        if(enabled_commands.get()&16){
            const auto *cmd=command.select(3);
            if(!cmd->group){
                switch(cmd->extra){
                case 0:completed+=turn_in_steps();break;
                case 1:completed+=reserved27();break;
                case 4:completed+=reserved26();break;
                }
            }
        }
        if(enabled_commands.get()&64)completed+=reflect_at_field_edges();
        if(enabled_commands.get()&4096)completed+=reserved29();
        if(enabled_commands.get()&(1ull<<32)){
            if(command.select(5)->clock.current<=0){enabled_commands.toggle(1ull<<32);++completed;}
            else command.select(5)->clock--;
        }
        if(command_budget)--command_budget;
    } while(completed);
    float distance=pace*game_speed.rate*field_scale*speed_scale;
    if(reflected.target_length>extent){
        extent+=distance;
        if(extent>reflected.target_length)extent=reflected.target_length;
    }else{
        end_only+=distance;
        const float speed=game_speed.rate;
        location.x+=velocity.x*speed*field_scale*speed_scale;
        location.y+=velocity.y*speed*field_scale*speed_scale;
        location.z+=velocity.z*speed*field_scale*speed_scale;
        if(reflected.travel_limit>0.f && end_only+extent>reflected.travel_limit){
            extent=reflected.travel_limit-end_only;reflected.target_length=extent;
            if(extent<=0.f)return 1;
        }
    }
    if(outside_grace.current>0 || inside_grace.current>0){
        if(outside_grace.current>0)outside_grace--;
        if(inside_grace.current>0)inside_grace--;
        return 0;
    }
    Vec tip{};motion_polar(tip,heading,extent);tip+=location;
    const auto outside=[this](const Vec &p){return p.x+beam_width<=-148.f || p.x-beam_width>=148.f || p.y+beam_width<=0.f || p.y-beam_width>=448.f;};
    return outside(location)&&outside(tip);
}
static_assert(__builtin_offsetof(LaserDataInf,outside_grace)==0x834&&__builtin_offsetof(LaserDataInf,inside_grace)==0x848&&__builtin_offsetof(LaserDataInf,command_budget)==0x85c);
static_assert(__builtin_offsetof(ReflectedLine,target_length)==0x10&&__builtin_offsetof(ReflectedLine,travel_limit)==0x18);

template<int index,unsigned long long bit> int LaserLineInf::apply_acceleration(){
    Clock &timer=command.select(index)->clock;
    const int limit=command.select(index)->life;
    if(timer.current>=limit){enabled_commands.clear(bit);return 1;}
    pace+=game_speed.rate*command.select(index)->travel_value;
    const Vec delta=command.select(index)->acceleration*game_speed.rate;
    velocity+=delta;
    if(LineWalls::absolute_value(velocity.x)>.0001f || LineWalls::absolute_value(velocity.y)>.0001f)
       heading=float(runtime_atan2(double(velocity.y),double(velocity.x)));
    command.select(index)->clock++;
    return 0;
}
int LaserLineInf::accelerate(){return apply_acceleration<1,4>();}
int LaserLineInf::accelerate_alternate(){return apply_acceleration<10,(1ull<<21)>();}

void LaserLineInf::update() {
    while(command_cursor<24) {
        const auto &item=reflected.motion_program[command_cursor];
        const unsigned encoded=item.kind;
        const unsigned long long kind=(encoded&0x40000000u)?static_cast<unsigned long long>(encoded&~0x40000000u)<<32:encoded;
        if(!kind || (!item.timing && enabled_commands.get()))return;
        switch(kind) {
        case 1: {
            enabled_commands.enable(kind);
            command.select(0)->clock.assign(0);
            command.select(0)->acceleration.z=0.f;
            break;
        }
        case 4: case (1u<<21): {
            const int phase=kind==4?1:10;
            enabled_commands.enable(kind);
            command.select(phase)->travel_value=kind==4?item.values[0]:(item.values[0]-pace)/float(item.arguments[0]);
            command.select(phase)->from.x=pattern_direction(field_side,heading,location,item.values[1],item.values[2]);
            command.select(phase)->clock.assign(0);
            command.select(phase)->life=item.arguments[0];
            const float speed=command.select(phase)->travel_value;
            const float angle=command.select(phase)->from.x;
            auto &axis=command.select(phase)->acceleration;
            axis.x=float(runtime_cos(double(angle))*double(speed));
            axis.y=float(runtime_sin(double(angle))*double(speed));
            if(command_cursor!=0&&reflected.notice>=0)notice.enqueue(reflected.notice,0);
            break;
        }
        case 8:
            enabled_commands.enable(kind);command.select(2)->travel_value=item.values[0];command.select(2)->from.x=item.values[1];
            command.select(2)->clock.assign(0);command.select(2)->life=item.arguments[0];
            if(command_cursor!=0&&reflected.notice>=0)notice.enqueue(reflected.notice,0);
            break;
        case 16: {
            enabled_commands.enable(kind);command.select(3)->from.x=item.values[0];command.select(3)->travel_value=item.values[1]<=-999.f?pace:item.values[1];
            command.select(3)->clock.assign(0);command.select(3)->life=item.arguments[0];command.select(3)->phase=item.arguments[1];command.select(3)->wall_flags=0;
            const long long selector=item.arguments[2];
            memcpy(&command.select(3)->extra,&selector,sizeof(selector));
            break;
        }
        case 64:
            if(item.arguments[0]>0){
                enabled_commands.enable(kind);command.select(4)->travel_value=item.values[0]<0.f?pace:item.values[0];
                --reflected.motion_program[command_cursor].arguments[0];command.select(4)->phase=item.arguments[0];
                command.select(4)->life=0;command.select(4)->wall_flags=item.arguments[1];
            } break;
        case 128: command_budget=item.arguments[0];break;
        case 256: inside_grace.assign(item.arguments[0]);break;
        case 512:
            arena->view->items->support_403d90(&head,trajectory_set[item.arguments[0]].animation+item.arguments[1]);
            head.related=nullptr;head.parent=nullptr;head.advance();break;
        case 1024: state=3;break;
        case 2048: notice.queue_at(item.arguments[0],location.x);break;
        case 4096: enabled_commands.enable(kind);command.select(6)->clock.assign(item.arguments[0]);break;
        case 8192:{
            FieldVolley child; clear_bytes(&child,0,sizeof(child));
            child.field_tag=-1;
            Vec tip{};motion_polar(tip,heading,extent);
            child.origin={location.x+tip.x,location.y+tip.y,0.f};
            child.mode=static_cast<FieldVolley::Pattern>(short(item.arguments[0]));
            child.first_command=item.arguments[1];child.columns=short(item.arguments[2]);child.rows=short(item.arguments[3]);
            child.direction=item.values[0]<=-999990.f?heading:item.values[0]>=999990.f?arena->player->aim_from(location):item.values[0];
            child.spacing=item.values[1];child.first_speed=item.values[2]<=-999990.f?pace:item.values[2];child.last_speed=item.values[3];
            const auto &next=reflected.motion_program[++command_cursor];
            child.kind_and_color[0]=unsigned(next.arguments[0]);child.kind_and_color[1]=unsigned(next.arguments[1]);
            const bool cancel_after=next.arguments[2]!=0;
            child.commands=reflected.motion_program;
            arena->view->emit_volley(child);
            ++command_cursor;
            if(cancel_after)cancel(0,0);
            continue;
        }
        case 32768:serial=item.arguments[0];break;
        case 65536:
            if(item.arguments[1]<1){command_cursor=item.arguments[0];continue;}
            if(command_repeats==0){command_repeats=item.arguments[1];command_cursor=item.arguments[0];continue;}
            if(command_repeats==1){command_repeats=0;break;}
            --command_repeats;command_cursor=item.arguments[0];continue;
        case (1u<<20):head.mode=item.arguments[0]!=0;break;
        case (1ull<<32):
            if(item.arguments[0]>0){enabled_commands.enable(kind);command.select(5)->clock.assign(item.arguments[0]);}
            break;
        }
        ++command_cursor;
    }
}
static_assert(__builtin_offsetof(LaserDataInf,command_cursor)==0x818&&__builtin_offsetof(LaserDataInf,command_repeats)==0x830&&__builtin_offsetof(LaserDataInf,field_side)==0x87c);

int LaserInfiniteInf::step(){
    if(advance_field_motion())return 1;
    suspend(0);
    near_end.size_for_laser(beam_width,extent);
    near_end.advance();
    if(end_only==0.f)far_end.advance();
    field&=~32u;return 0;
}
void LaserInfiniteInf::update(){
    while(command_cursor<24) {
        const FieldDirective &next=packet.commands[command_cursor];
        unsigned long long kind=next.kind;
        if(next.kind&0x40000000u)kind=static_cast<unsigned long long>(next.kind&~0x40000000u)<<32;
        if(!kind||(!next.timing&&enabled_commands.get()))return;
        switch(kind) {
        case 128:command_budget=next.arguments[0];break;
        case 1024:state=3;break;
        case (1u<<20):near_end.mode=next.arguments[0]!=0;break;
        }
        ++command_cursor;
    }
}

int LaserInfiniteInf::advance_field_motion(){
    if((field&32)||!storage)return 0;
    field=(field&~64u)|32u;
    update();
    if(enabled_commands.get()) {
        if(enabled_commands.get()&(1ull<<32)){
            if(command.select(5)->clock.current<=0)enabled_commands.toggle(1ull<<32);
            else command.select(5)->clock--;
        }
        if(command_budget)--command_budget;
    }
    if(packet.width>extent){
        extent+=pace*game_speed.rate;
        if(extent>packet.width)extent=packet.width;
    }
    heading=wrap(heading+packet.length*game_speed.rate);
    location=packet.position;
    if((packet.flags&1) && static_cast<EnemyManager *>(arena->focus_gate)->keys[0].get())
        location=static_cast<EnemyManager *>(arena->focus_gate)->keys[0].get()->position;
    location+=packet.velocity*game_speed.rate;
    if(packet.argument!=0.f){
        Vec translated{};motion_polar(translated,heading,packet.argument);
        location.x+=translated.x; location.y+=translated.y;
    }
    switch(state){
    case 3:
        if(age.current>=packet.timing_a){age.set(0);state=4;}break;
    case 4:
        if(age.current<packet.timing_b){
            beam_width=age.fraction*packet.offset/float(packet.timing_b);
            break;
        }
        age.set(0);state=2;beam_width=packet.offset;
        [[fallthrough]];
    case 2:
        if(age.current<packet.timing_c)break;
        age.set(0);state=5;
        [[fallthrough]];
    case 5:
        if(age.current>=packet.timing_d)return 1;
        beam_width=packet.offset-age.fraction*packet.offset/float(packet.timing_d);
        break;
    }
    return 0;
}
int LaserInfiniteInf::draw(){
    near_end.pose_and_draw(location,heading);
    if(end_only==0.f){
        far_end.draw_at(location);
    }
    return 0;
}

int LaserInfiniteInf::refresh_contact(LaserHitbox *out){
    field|=0x40;
    auto *box=static_cast<LaserHitbox*>(storage);
    box->flags &= ~8u;
    if((state!=4 && state!=2) || !(extent>16.f)) return 0;
    Vec middle{};
    const float width=beam_width<32.f? beam_width*.5f : beam_width-(beam_width+16.f)/3.f;
    motion_polar(middle,heading,extent/2.f);
    const float distance=extent*.95f;
    box->center=middle+location;
    box->heading=heading;box->previous_heading=heading;
    box->flags=(box->flags&~3u)|12u;
    box->pace=0.f;box->reach=distance;box->width=width;
    if(out)*out=*box;
    return 1;
}

extern "C" const char field_hitbox_description[];
int LaserInfiniteInf::initialize(void *data) {
    packet=*static_cast<const InfiniteFieldLaser*>(data);
    const int seat=packet.group;
    appearance=packet.resource;variant=packet.variant;field_side=seat;arena=&drop_sides[seat];
    state=3;task_frame=1;
    field_tint=0xffd08080u;
    if(trajectory_set[appearance].impact_family==6)field_tint=trajectory_set[appearance].palette.rows[variant].tint;
    near_end.support_404cf0();near_end.callback=2;near_end.actor_data=this;
    arena->lasers->images->support_4c19c0(&near_end,trajectory_set[appearance].animation);
    near_end.signal(2);near_end.advance();
    near_end.mode=1;near_end.style=1;near_end.g[0]=0;near_end.g[1]=2;near_end.viewport=1;
    arena->lasers->images->install(&far_end,58+packet.variant);
    far_end.signal(2);far_end.advance();far_end.mode=1;far_end.style=1;far_end.viewport=1;
    if(packet.effect>=0)notice.queue_at(packet.effect,0.f);
    location=packet.position;
    if(packet.argument!=0.f) {
        Vec delta{};motion_polar(delta,packet.angle,packet.argument);
        location.x+=delta.x;location.y+=delta.y;
    }
    extent=packet.delta;pace=packet.speed;heading=packet.angle;
    command_cursor=packet.style;beam_width=2.f;serial=packet.reserved;
    spawn_clock.assign(0);pose_phase=0;
    storage=field_laser_pool->allocate_hitbox(field_hitbox_description);storage_count=1;
    return 0;
}
LaserHitbox *LaserPool::allocate_hitbox(const char *) {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<LaserHitbox> pool(&resource);
    return pool.new_object<LaserHitbox>();
}
