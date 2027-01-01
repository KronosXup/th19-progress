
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
    obj->~LaserDataInf();acquire(allocation_mutex());release_actor_record(obj);leave(&allocation_mutex());
}
inline void LaserDataInf::advance_on(LaserInf &owner) {
    if(bits.sleeping) {suspend(1);return;}
    if(step()) {
        detach();owner.detach(this);this->~LaserDataInf();
        acquire(allocation_mutex());release_actor_record(this);leave(&allocation_mutex());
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

#include "laser_visual.h"
void LaserVisual::select_beam_mode(){mode=1;}
#include "laser_families.h"
#include "beam_laser.h"
void LaserBeamInf::persistent(unsigned active) {
    // The packet's original persistence bit occupies its low flag bit.
    packet.flags=(packet.flags&~1u)|(active&1);
}
static_assert(sizeof(LaserBeamInf)==0x2320 && sizeof(LaserInfiniteInf)==0x1978 && sizeof(LaserLineInf)==0x1f88);

#include "curve_pool.h"
#include "curve_laser.h"
CurveSample::CurveSample():direction(0.f,0.f,0.f),origin(0.f,0.f,0.f) {
    next=nullptr;previous=nullptr;start=0.f;end=0.f;mode=0;
    heading=0.f;speed=0.f;acceleration=0.f;turn=0.f;
}
CurveSample *LaserCurveInf::append_segment(float time) {
    CurveSample *last=&sample_list;
    while(last->next)last=last->next;
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<CurveSample> allocator(&resource);
    CurveSample *node=allocator.new_object<CurveSample>();
    if(node) {
        last->end=time;
        node->start=time;
        node->next=nullptr;
        node->previous=last;
    }
    last->next=node;
    return node;
}
void CurveSample::sample_at(Vec *position,float *pace,float *angle,float time) const {
    const float elapsed=time-start;
    if(mode==0) {
        position->x=elapsed*direction.x*speed+origin.x;
        position->y=elapsed*direction.y*speed+origin.y;
        position->z=elapsed*direction.z*speed+origin.z;
        *pace=speed;*angle=heading;
    } else if(mode==1) {
        if(turn<-990.f) {
            const float sum=elapsed*acceleration+speed*2.f;
            const float steps=elapsed+1.f;
            position->x=sum*direction.x*steps/2.f+origin.x;
            position->y=sum*direction.y*steps/2.f+origin.y;
            position->z=sum*direction.z*steps/2.f+origin.z;
            *pace=elapsed*acceleration+speed;*angle=heading;
        } else {
            Vec velocity(0.f,0.f,0.f),increase(0.f,0.f,0.f);
            motion_polar(velocity,heading,speed);
            motion_polar(increase,turn,acceleration);
            velocity+=increase;
            *position=origin+velocity*elapsed;
            *pace=velocity.length_xy();*angle=velocity.angle_xy();
        }
    } else if(mode==2) {
        Vec location=origin,step(0.f,0.f,0.f);
        float bearing=heading,velocity=speed;
        const int frames=int(elapsed);
        for(int i=0;i<frames;++i) {
            motion_polar(step,bearing,velocity);
            bearing=wrap(bearing+turn);
            velocity+=acceleration;
            location+=step;
        }
        motion_polar(step,bearing,velocity);
        float whole=float(frames);
        if(whole>elapsed)whole-=1.f;
        *position=location+step*(elapsed-whole);
        *pace=velocity;*angle=bearing;
    }
}
void CurveSample::sample_previous(Vec *position,float *pace,float *angle,const Vec *next_position,float next_speed,float next_heading,float time) const {
    if(mode==0) {
        *position=*next_position-direction*speed;
        *pace=speed;*angle=heading;
    } else if(mode==1) {
        if(turn<-990.f) {
            *position=*next_position-direction*(next_speed-acceleration);
            *pace=speed-acceleration;*angle=next_heading;
        } else {
            Vec reverse(0.f,0.f,0.f),change(0.f,0.f,0.f);
            motion_polar(reverse,next_heading,-next_speed);
            motion_polar(change,turn,-acceleration);
            reverse+=change;
            *position=reverse+*next_position;
            *pace=reverse.length_xy();*angle=reverse.angle_xy();
        }
    } else if(mode==2) {
        Vec step(0.f,0.f,0.f);
        motion_polar(step,next_heading,next_speed);
        float whole=float(int(time));
        if(whole>time)whole-=1.f;
        *position=*next_position-step*(time-whole);
        *pace=next_speed-acceleration;
        *angle=wrap(next_heading-turn);
        motion_polar(step,*angle,*pace);
        *position=*position-step*(1.f-time+whole);
    }
}
void CurveSample::resolve_at(Vec *position,float *pace,float *angle,const Vec *next_position,float next_speed,float next_heading,float time,int backwards) const {
    for(auto *segment=this;segment;segment=segment->next) {
        if(time>=segment->start && time<segment->end) {
            if(!backwards)segment->sample_at(position,pace,angle,time);
            else segment->sample_previous(position,pace,angle,next_position,next_speed,next_heading,time);
            return;
        }
    }
}
LaserCurveInf::~LaserCurveInf(){
        for(auto *p=sample_list.next;p;){auto *next=p->next;curve_allocator->return_sample(p);p=next;}
        sample_list.next=nullptr;
        if(void *p=indices){acquire(allocation_mutex());release(p);leave(&allocation_mutex());indices=nullptr;}
        if(void *p=positions){acquire(allocation_mutex());release(p);leave(&allocation_mutex());positions=nullptr;}
    }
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
            object->~LaserDataInf();acquire_laser_storage(allocation_mutex());
            ::operator delete(object);leave(&allocation_mutex());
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
    field->images=field_load_animation_bank(7,"bullet.anm");
    if(!field->images) {
        role_log_error(&field_log_channel,field_missing_animation_message);
        field_laser_pool->remove_task(field);
        return nullptr;
    }
    auto *step=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&update_field_lasers));
    step->flags&=~2u;step->argument=field;FieldJobs::Chain::insert_update(step,36);field->update_task=step;
    auto *draw=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&draw_field_lasers));
    draw->flags&=~2u;draw->argument=field;FieldJobs::Chain::insert_draw(draw,39);field->draw_task=draw;
    drop_sides[seat].lasers=field;field->side=seat;field->field_side=&drop_sides[seat];
    field->active.reset_for(field);
    return field;
}

inline TaskInf::TaskInf(FieldOwner){task_flags=0;task_flags|=2u;update_task=nullptr;draw_task=nullptr;}

LaserInf::LaserInf():TaskInf(FieldOwner{}),count(0),serial(0x10000),position(0,0,0),dimensions(0,0,0),images(nullptr),grid_y(0),side(0),field_side(nullptr) {}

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
    LineWalls::crossing(&reflected.position.x,&reflected.position.y,x1,y1,x2,y2,tip.x,tip.y,location.x,location.y);
    reflected.position.z=0.f;
    reflected.angle=vertical ? wrap(-heading-pi) : -heading;
    reflected.speed=command.select(4)->travel_value;
    reflected.extra=0;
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
    if(reflected.script>=0)notice.enqueue(reflected.script,0);
    return 1;
}

int LaserLineInf::turn_in_steps(){
    float speed;
    if(command.select(3)->clock.current>=command.select(3)->life){
        if(reflected.script>=0)notice.enqueue(reflected.script,0);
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

static_assert(__builtin_offsetof(LineFieldLaser,flags)==0x34);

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
    if(reflected.width>extent){
        extent+=distance;
        if(extent>reflected.width)extent=reflected.width;
    }else{
        end_only+=distance;
        const float speed=game_speed.rate;
        location.x+=velocity.x*speed*field_scale*speed_scale;
        location.y+=velocity.y*speed*field_scale*speed_scale;
        location.z+=velocity.z*speed*field_scale*speed_scale;
        if(reflected.first>0.f && end_only+extent>reflected.first){
            extent=reflected.first-end_only;reflected.width=extent;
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
static_assert(__builtin_offsetof(LineFieldLaser,width)==0x10&&__builtin_offsetof(LineFieldLaser,first)==0x18);

extern "C" double __cdecl runtime_abs(double x);
int LaserLineInf::accelerate() {
    auto &time=command.select(1)->clock;
    int end=command.select(1)->life;
    if(time.current>=end){enabled_commands.clear(4);return 1;}
    float speed=game_speed.rate;
    pace+=speed*command.select(1)->travel_value;
    velocity+=command.select(1)->acceleration*game_speed.rate;
    if(float(runtime_abs(velocity.x))>.0001f || float(runtime_abs(velocity.y))>.0001f) {
        float result=float(runtime_atan2(double(velocity.y),double(velocity.x)));
        heading=result;
    }
    command.select(1)->clock++;
    return 0;
}
int LaserLineInf::accelerate_alternate() {
    auto &time=command.select(10)->clock;
    int end=command.select(10)->life;
    if(time.current>=end){enabled_commands.clear(1ull<<21);return 1;}
    float speed=game_speed.rate;
    pace+=speed*command.select(10)->travel_value;
    velocity+=command.select(10)->acceleration*game_speed.rate;
    if(float(runtime_abs(velocity.x))>.0001f || float(runtime_abs(velocity.y))>.0001f) {
        float result=float(runtime_atan2(double(velocity.y),double(velocity.x)));
        heading=result;
    }
    command.select(10)->clock++;
    return 0;
}

void LaserLineInf::update() {
    while(command_cursor<24) {
        const auto &item=reflected.commands[command_cursor];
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
            if(command_cursor!=0&&reflected.script>=0)notice.enqueue(reflected.script,0);
            break;
        }
        case 8:
            enabled_commands.enable(kind);command.select(2)->travel_value=item.values[0];command.select(2)->from.x=item.values[1];
            command.select(2)->clock.assign(0);command.select(2)->life=item.arguments[0];
            if(command_cursor!=0&&reflected.script>=0)notice.enqueue(reflected.script,0);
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
                --reflected.commands[command_cursor].arguments[0];command.select(4)->phase=item.arguments[0];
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
            const auto &next=reflected.commands[++command_cursor];
            child.kind_and_color[0]=unsigned(next.arguments[0]);child.kind_and_color[1]=unsigned(next.arguments[1]);
            const bool cancel_after=next.arguments[2]!=0;
            child.commands=reflected.commands;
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

#include "laser_player_contact.inl"

int LaserCurveInf::advance_field_motion() {
    if(field&0x20)return 0;
    field=(field&~0x40u)|0x20u;
    int completed;
    do {
        update();
        if(!enabled_commands.get())break;
        completed=0;
        if(enabled_commands.get()&1)completed+=reserved21();
        if(enabled_commands.get()&4)completed+=accelerate();
        if(enabled_commands.get()&8)completed+=reserved24();
        if(enabled_commands.get()&16) {
            auto *cmd=command.select(3);
            if(!cmd->group) {
                switch(cmd->extra) {
                case 0:completed+=turn_in_steps();break;
                case 1:completed+=reserved27();break;
                case 4:completed+=reserved26();break;
                }
            }
        }
        if(enabled_commands.get()&64)completed+=reflect_at_field_edges();
        if(enabled_commands.get()&4096)completed+=reserved29();
        if(enabled_commands.get()&(1ull<<33))completed+=reserved31();
        if(enabled_commands.get()&256)completed+=reserved32();
        if(enabled_commands.get()&(1ull<<32)) {
            if(command.select(5)->clock.current<=0){enabled_commands.toggle(1ull<<32);++completed;}
            else command.select(5)->clock--;
        }
        if(command_budget)--command_budget;
    } while(completed);
    if(buffer_mode) {
        for(int i=packet.position_count-1;i>0;--i)positions[i]=positions[i-1];
        positions[0].length=pace;
        positions[0].velocity=velocity;
        positions[0].position+=velocity;
        positions[0].heading=heading;
    } else if(!(field&0x10)) {
        bool backwards=false;
        for(int i=0;i<packet.position_count;++i) {
            auto &point=positions[i];
            float time=display_clock.fraction-float(i);
            if(time>=0.f) {
                const CurveSample *segment=&sample_list;
                for(;segment;segment=segment->next)if(time>=segment->start && time<segment->end)break;
                if(segment) {
                    if(backwards)segment->sample_previous(&point.position,&point.length,&point.heading,&positions[i-1].position,positions[i-1].length,positions[i-1].heading,time);
                    else segment->sample_at(&point.position,&point.length,&point.heading,time);
                }
                backwards=true;
            } else {
                point.position=packet.origin;
                point.velocity=Vec(0.f,0.f,0.f);
                point.heading=packet.initial_heading;
                point.length=packet.initial_speed;
            }
        }
    }
    if(outside_grace.current>0 || (enabled_commands.get()&256)) {
        outside_grace--;
        return 0;
    }
    for(int i=0;i<packet.position_count;++i) {
        const Vec &p=positions[i].position;
        if(!(p.x+beam_width<=-148.f || p.x-beam_width>=148.f || p.y+beam_width<=0.f || p.y-beam_width>=448.f))return 0;
    }
    return 1;
}

void LaserCurveInf::update() {
    while(command_cursor<24) {
        auto &item=packet.motion_program[command_cursor];
        const unsigned encoded=item.kind;
        const unsigned long long kind=(encoded&0x40000000u)?static_cast<unsigned long long>(encoded&~0x40000000u)<<32:encoded;
        if(!kind || (!item.timing && enabled_commands.get()) || (enabled_commands.get()&kind))return;
        switch(kind) {
        case 1:
            enabled_commands.enable(kind);command.select(0)->clock.assign(0);command.select(0)->acceleration.z=0.f;break;
        case 4:case 8: {
            auto *segment=append_segment(float(item.arguments[1]));
            segment->mode=kind==4?1:2;
            segment->previous->sample_at(&segment->origin,&segment->speed,&segment->heading,segment->previous->end);
            segment->origin.z=0.f;
            motion_polar(segment->direction,segment->heading,1.f);segment->direction.z=0.f;
            segment->acceleration=item.values[0];segment->turn=item.values[1];
            if(item.arguments[0]>=0) {
                segment->end=float(item.arguments[0])+float(item.arguments[1]);
                segment=append_segment(segment->end);
                segment->mode=0;
                segment->previous->sample_at(&segment->origin,&segment->speed,&segment->heading,segment->previous->end);
                segment->origin.z=0.f;
                motion_polar(segment->direction,segment->heading,1.f);segment->direction.z=0.f;
            }
            segment->end=999999.f;
            break;
        }
        case 16: {
            enabled_commands.enable(kind);
            command.select(3)->from.x=item.values[0];
            command.select(3)->travel_value=item.values[1]>-999.f?item.values[1]:pace;
            command.select(3)->clock.assign(0);
            command.select(3)->life=item.arguments[0];command.select(3)->phase=item.arguments[1];command.select(3)->wall_flags=0;
            const long long selector=item.arguments[2];memcpy(&command.select(3)->extra,&selector,sizeof(selector));
            break;
        }
        case 64:
            if(item.arguments[0]>0){enabled_commands.enable(kind);command.select(4)->travel_value=item.values[0]>=0.f?item.values[0]:pace;--item.arguments[0];command.select(4)->phase=item.arguments[0];command.select(4)->life=0;command.select(4)->wall_flags=item.arguments[1];}break;
        case 128:command_budget=item.arguments[0];break;
        case 256:enabled_commands.enable(kind);command.select(11)->clock.assign(item.arguments[0]);command.select(11)->life=item.arguments[1];break;
        case 512:
            arena->view->items->support_403d90(&first,trajectory_set[item.arguments[0]].animation+item.arguments[1]);first.related=nullptr;first.parent=nullptr;first.advance();break;
        case 1024:state=3;break;
        case 2048:notice.queue_at(item.arguments[0],location.x);break;
        case 4096:enabled_commands.enable(kind);command.select(6)->clock.assign(item.arguments[0]);break;
        case 8192: {
            FieldVolley child;clear_bytes(&child,0,sizeof(child));child.field_tag=-1;
            Vec tip(0.f,0.f,0.f);motion_polar(tip,heading,extent);
            child.origin=Vec(tip.x+location.x,tip.y+location.y,0.f);
            child.mode=static_cast<FieldVolley::Pattern>(short(item.arguments[0]));child.first_command=item.arguments[1];child.columns=short(item.arguments[2]);child.rows=short(item.arguments[3]);
            child.direction=item.values[0]<=-999990.f?heading:item.values[0]>=999990.f?arena->player->aim_from(location):item.values[0];
            child.spacing=item.values[1];child.first_speed=item.values[2]<=-999990.f?pace:item.values[2];child.last_speed=item.values[3];
            auto &next=packet.motion_program[++command_cursor];
            child.kind_and_color[0]=unsigned(next.arguments[0]);child.kind_and_color[1]=unsigned(next.arguments[1]);
            const bool cancel_after=next.arguments[2]!=0;
            child.commands=packet.motion_program;
            arena->view->emit_volley(child);++command_cursor;
            if(cancel_after)cancel(0,0);continue;
        }
        case 32768:serial=item.arguments[0];break;
        case 65536:command_cursor=item.arguments[0];continue;
        case 0x100000:first.mode=item.arguments[0]!=0;break;
        case 0x10000000:field=(field&~0x10u)|((unsigned(item.arguments[0])&1u)<<4);break;
        case (1ull<<32):if(item.arguments[0]>0){enabled_commands.enable(kind);command.select(5)->clock.assign(item.arguments[0]);}break;
        case (1ull<<33):
            enabled_commands.enable(kind);buffer_mode=1;
            command.select(7)->travel_value=item.values[0];command.select(7)->from.x=item.values[1];command.select(7)->acceleration.x=item.values[2];
            command.select(7)->clock.assign(0);command.select(7)->life=item.arguments[0];break;
        }
        ++command_cursor;
    }
}

extern "C" double __cdecl runtime_abs(double x);
int LaserCurveInf::accelerate() {
    auto &time=command.select(1)->clock;
    int end=command.select(1)->life;
    if(time.current>=end){enabled_commands.clear(4);return 1;}
    float speed=game_speed.rate;
    pace+=speed*command.select(1)->travel_value;
    velocity+=command.select(1)->acceleration*game_speed.rate;
    if(float(runtime_abs(velocity.x))>.0001f || float(runtime_abs(velocity.y))>.0001f) {
        float result=float(runtime_atan2(double(velocity.y),double(velocity.x)));
        heading=result;
    }
    command.select(1)->clock++;
    return 0;
}
int LaserCurveInf::reserved24() {
    if(command.select(2)->clock.current>=command.select(2)->life){enabled_commands.clear(8);return 1;}
    heading=support_404320(heading,game_speed.rate*command.select(2)->from.x);
    pace+=game_speed.rate*command.select(2)->travel_value;
    motion_polar(velocity,heading,pace);
    command.select(2)->clock++;
    return 0;
}
int LaserCurveInf::turn_in_steps() {
    float speed;
    if(command.select(3)->clock.current>=command.select(3)->life) {
        if(packet.turn_notice>=0)notice.enqueue(packet.turn_notice,0);
        ++command.select(3)->wall_flags;
        heading+=command.select(3)->from.x;
        pace=command.select(3)->travel_value;
        speed=pace;
        command.select(3)->clock.assign(0);
        if(command.select(3)->wall_flags>=command.select(3)->phase) {
            motion_polar(velocity,heading,speed);enabled_commands.clear(16);return 1;
        }
    } else speed=pace-command.select(3)->clock.fraction*pace/float(command.select(3)->life);
    motion_polar(velocity,heading,speed);
    command.select(3)->clock++;
    return 0;
}
int LaserCurveInf::reserved31() {
    if(command.select(7)->clock.current>=command.select(7)->life){enabled_commands.clear(1ull<<33);return 1;}
    location=positions[0].position;
    const float aim=arena->player->aim_from(location);
    const float angle=support_404320(command.select(7)->from.x,aim);
    Vec desired(0.f,0.f,0.f);
    motion_polar(desired,angle,command.select(7)->travel_value);
    velocity.support_404a20((desired-velocity).support_403b40(command.select(7)->acceleration.x));
    velocity.z=0.f;pace=velocity.length_xy();heading=velocity.angle_xy();
    command.select(7)->clock++;
    return 0;
}
int LaserCurveInf::reserved32() {
    command.select(11)->clock--;
    if(command.select(11)->clock.current<=0){enabled_commands.toggle(256);return 1;}
    return 0;
}

int LaserCurveInf::initialize(void *data) {
    packet=*static_cast<const CurveBirthPacket*>(data);
    shortened_lifetime=packet.lifetime;
    appearance=packet.appearance;variant=packet.effect_variant;
    select_side(packet.side);state=2;task_frame=2;
    first.support_404cf0();
    if(appearance==1) {
        arena->lasers->images->support_4c19c0(&first,325);contact_scale=1.1f;
    } else if(appearance==2) {
        static_cast<EnemyManager*>(arena->focus_gate)->script_banks[3]->support_4c19c0(&first,11);contact_scale=.55f;
    } else {
        first.callback=3;first.actor_data=this;
        arena->lasers->images->support_4c19c0(&first,appearance+145);contact_scale=1.1f;
    }
    field_tint=0xffd08080u;
    if(trajectory_set[appearance].impact_family==6)field_tint=trajectory_set[appearance].palette.rows[variant].tint;
    first.signal(2);first.advance();buffer_mode=packet.initial_buffer_mode;
    first.mode=1;first.style=1;first.g[0]=0;first.g[1]=2;first.viewport=1;
    arena->lasers->images->support_403d90(&last,58+variant);
    last.related=nullptr;last.parent=nullptr;last.advance();last.signal(2);last.advance();
    last.mode=1;last.style=1;last.viewport=1;
    indices=::operator new(unsigned(packet.position_count)*56u);
    if(!indices)return -1;
    positions=static_cast<CurvePosition*>(::operator new(unsigned(packet.position_count)*sizeof(CurvePosition)));
    if(!positions)return -1;
    clear_bytes(indices,0,unsigned(packet.position_count)*56u);clear_bytes(positions,0,unsigned(packet.position_count)*sizeof(CurvePosition));
    location=packet.origin;
    if(packet.origin_shift!=0.f) {
        Vec translate(0.f,0.f,0.f);motion_polar(translate,packet.initial_heading,packet.origin_shift);
        location.x+=translate.x;location.y+=translate.y;
        packet.origin_shift=0.f;packet.origin=location;
    }
    beam_width=packet.initial_width;heading=packet.initial_heading;pace=packet.initial_speed;
    motion_polar(velocity,heading,pace);velocity.z=0.f;
    for(int i=0;i<packet.position_count;++i) {
        positions[i].position=location;positions[i].velocity=Vec(0.f,0.f,0.f);
        positions[i].heading=packet.initial_heading;positions[i].length=packet.initial_speed;
    }
    display_clock.writable_fraction()=packet.initial_fraction;
    display_clock.current=int(packet.initial_fraction);display_clock.previous=int(packet.initial_fraction)-1;
    if(packet.parent_samples) {
        const auto *source=reinterpret_cast<const CurveSample*>(packet.parent_samples);
        auto *dest=&sample_list;*dest=*source;
        while(source->next) {
            debug_memory_resource resource;
            std::pmr::polymorphic_allocator<CurveSample> allocator(&resource);
            dest->next=allocator.new_object<CurveSample>();
            if(!dest->next)return -1;
            dest=dest->next;source=source->next;*dest=*source;
        }
        packet.parent_samples=nullptr;command_cursor=99;
    } else {
        sample_list.next=nullptr;sample_list.speed=pace;sample_list.heading=wrap(heading);
        motion_polar(sample_list.direction,heading,1.f);sample_list.direction.z=0.f;sample_list.origin=location;
        sample_list.mode=0;sample_list.start=0.f;sample_list.end=999999.f;command_cursor=packet.initial_command;
    }
    positions[0].velocity=velocity;
    bool backwards=false;
    for(int i=0;i<packet.position_count;++i) {
        auto &point=positions[i];float time=display_clock.fraction-float(i);
        if(time>=0.f) {
            const CurveSample *segment=&sample_list;
            while(segment && !(time>=segment->start && time<segment->end))segment=segment->next;
            if(segment) {
                if(backwards)segment->sample_previous(&point.position,&point.length,&point.heading,&positions[i-1].position,positions[i-1].length,positions[i-1].heading,time);
                else segment->sample_at(&point.position,&point.length,&point.heading,time);
            }
            backwards=true;
        } else {
            point.position=packet.origin;point.velocity=Vec(0.f,0.f,0.f);point.heading=packet.initial_heading;point.length=packet.initial_speed;
        }
    }
    outside_grace.assign(30);
    if(packet.birth_effect>=0)notice.enqueue(packet.birth_effect,0);
    spawn_clock.assign(0);speed_scale=1.f;field_scale=1.f;
    storage_count=packet.position_count-1;
    acquire_laser_storage(allocation_mutex());
    storage=::operator new(unsigned(storage_count)*sizeof(LaserHitbox));
    leave(&allocation_mutex());
    return storage?0:-1;
}

extern "C" {extern int playfield_origin_x[2],playfield_origin_y[2];}
static float curve_normal_heading(float current,float previous,float perpendicular,bool first) {
    const float now=wrap(current+perpendicular);
    if(first)return now;
    const float prior=wrap(previous+perpendicular);
    float difference;
    if(prior-now>pi)difference=prior-(pi*2.f+now);
    else if(now-prior>pi)difference=prior-(now-pi*2.f);
    else difference=prior-now;
    return wrap(now+wrap(wrap(difference)/2.f));
}
int LaserCurveInf::draw() {
    auto *vertices=static_cast<CurveVertex*>(indices);
    float progress=0.f;
    for(int i=0;i<packet.position_count;++i) {
        const auto &sample=positions[i];const float prior=i?positions[i-1].heading:sample.heading;
        for(int side=0;side<2;++side) {
            auto &vertex=*vertices++;
            vertex.rhw=1.f;vertex.color=0xffffffffu;vertex.u=progress;vertex.v=side?first.y1:first.y0;
            const float angle=curve_normal_heading(sample.heading,prior,side?-pi/2.f:pi/2.f,i==0);
            motion_polar(vertex.position,angle,packet.initial_width*.5f);
            vertex.position.x+=sample.position.x;vertex.position.y+=sample.position.y;
            vertex.position.x+=float(playfield_origin_x[field_side]);vertex.position.y+=float(playfield_origin_y[field_side]);vertex.position.z=0.f;
        }
        progress+=1.f/float(packet.position_count-1);
    }
    first.flags|=0x20000;
    animation->render_strip(&first,static_cast<CurveVertex*>(indices),packet.position_count*2);
    if(packet.position_count>=display_clock.current) {
        last.pos=positions[packet.position_count-1].position;
        animation->render_object(&last);
    }
    return 0;
}

// Geometry shared with the existing accepted point-rectangle helper.
bool curve_point_in_rectangle(float x,float y,float w,float h,float angle,float px,float py) {
    px-=x;py-=y;
    if(angle!=0.f) {
        const float sine=wave_sin(-angle),cosine=wave_cos(-angle);
        const Pair rotated{px*cosine-py*sine,px*sine+py*cosine};px=rotated.x;py=rotated.y;
    }
    return LineWalls::absolute_value(px)<=w/2.f && LineWalls::absolute_value(py)<=h/2.f;
}
int LaserCurveInf::step() {
    if(advance_field_motion())return -1;
    suspend(0);first.advance();last.advance();
    display_clock.add(speed_scale*field_scale);
    field&=~0x20u;return 0;
}

bool curve_point_in_ellipse(float px,float py,float cx,float cy,float major,float minor,float angle) {
    const float x=px-cx,y=py-cy;
    const float sine=wave_sin(-angle),cosine=wave_cos(-angle);
    const float rx=x*cosine-y*sine,ry=y*cosine+x*sine;
    return ry*ry/(minor*minor)+rx*rx/(major*major)<=1.f;
}
bool curve_point_in_polygon(float px,float py,float cx,float cy,int sides,float radius,float angle) {
    return FieldClearShape::inside_polygon(px,py,FieldClearShape::Vertex(cx,cy,0.f),sides,radius,angle);
}
bool curve_point_in_star(float px,float py,float cx,float cy,int sides,float outer,float inner,float angle) {
    return FieldClearShape::inside_star(px,py,cx,cy,sides,outer,inner,angle);
}
int LaserCurveInf::detach() {
    for(auto *p=sample_list.next;p;){auto *next=p->next;curve_allocator->return_sample(p);p=next;}
    sample_list.next=nullptr;
    if(void *p=indices){acquire_laser_storage(allocation_mutex());::operator delete(p);leave(&allocation_mutex());indices=nullptr;}
    if(void *p=positions){acquire_laser_storage(allocation_mutex());::operator delete(p);leave(&allocation_mutex());positions=nullptr;}
    return 0;
}

static bool laser_boss_contact(DropSide *arena,const Vec &point,bool verify_enemy) {
    auto *enemy=static_cast<EnemyManager*>(arena->focus_gate);
    if(verify_enemy&&!enemy->support_40b4b0(0))return false;
    Object *sprite=enemy->support_40b4b0(0)->get_visual(0);
    const float height=animation->resources[sprite->other_file]->entries[sprite->index].h*.75f;
    sprite=enemy->support_40b4b0(0)->get_visual(0);
    const float width=animation->resources[sprite->other_file]->entries[sprite->index].w*.75f;
    const float y=enemy->support_40b4b0(0)->position.y;
    const float x=enemy->support_40b4b0(0)->position.x;
    return laser_geometry::circle_rect(Vec(x,y,0.f),width,height,0.f,point,8.f);
}
static int laser_contact_value(float pace,float width,bool infinite){
    int points=infinite?18:15;
    if(!infinite){
        if(pace>=12.f)points*=3;
        else if(pace>=4.f && pace<12.f)points=int(float(points)*((pace-4.f)/8.f*2.f+1.f));
    }
    if(width>=96.f)points=int(float(points)+(96.f-16.f)/80.f*3.f+1.f);
    else if(width>=16.f && width<96.f)points=int(float(points)+(width-16.f)/80.f*3.f+1.f);
    return points;
}
int LaserCurveInf::contact10(const Vec *center,const Vec *size,float angle,int,int budget,int *boss_touched) {
    if(budget && command_budget)return 0;
    int total=0;
    for(int i=0;i<packet.position_count;++i) {
        const Vec point=positions[i].position;
        if(!*boss_touched && laser_boss_contact(arena,point,false))*boss_touched=1;
        if(!curve_point_in_rectangle(center->x,center->y,size->x,size->y,angle,point.x,point.y))continue;
        ++total;
        arena->lasers->grid_y+=laser_contact_value(pace,beam_width,false);
    }
    return total;
}

int LaserLineInf::initialize(void *data) {
    reflected=*static_cast<const LineFieldLaser*>(data);
    const int seat=reflected.mode;
    state=2;task_frame=0;field_side=seat;
    appearance=reflected.resource;variant=reflected.variant;arena=&drop_sides[seat];
    field_tint=0xffd08080u;
    if (trajectory_set[appearance].impact_family==6)field_tint=trajectory_set[appearance].palette.rows[variant].tint;
    head.support_404cf0();head.callback=2;head.actor_data=this;
    arena->lasers->images->support_4c19c0(&head,trajectory_set[appearance].animation);
    head.signal(2);head.advance();head.mode=1;head.style=1;head.g[0]=0;head.g[1]=2;head.viewport=1;
    arena->lasers->images->install(&middle,reflected.variant+58);
    middle.signal(2);middle.advance();middle.mode=1;middle.style=1;middle.viewport=1;
    if(appearance>17 && appearance!=38)arena->lasers->images->install(&tail,reflected.variant+85);
    else {
        arena->lasers->images->install(&tail,reflected.variant+93);
        tail.mode=1;
    }
    tail.viewport=1;
    outside_grace.assign(30);inside_grace.assign(3);
    if(reflected.group>=0)notice.queue_at(reflected.group,0.f);
    spawn_clock.assign(0);display_clock.assign(0);
    location=reflected.position;
    if(reflected.extra!=0.f) {
        Vec translation{};motion_polar(translation,reflected.angle,reflected.extra);
        location.x+=translation.x;location.y+=translation.y;
    }
    extent=reflected.delta;beam_width=reflected.last;pace=reflected.speed;heading=reflected.angle;
    end_only=extent>reflected.width?.01f:0.f;
    motion_polar(velocity,heading,pace);
    command_cursor=reflected.kind;
    speed_scale=1.f;field_scale=1.f;
    storage=field_laser_pool->allocate_hitbox(field_hitbox_description);storage_count=1;
    return 0;
}


#include "laser_segment_contacts.inl"

int LaserDataInf::score_contact_samples(const Vec *center,const Vec *size,float angle,int budget,int *boss_touched,bool infinite){
    if(budget && command_budget)return 0;
    const float stride=16.f;
    const float dx=location.x-center->x,dy=location.y-center->y;
    const float sn=wave_sin(angle),cs=wave_cos(angle);
    Vec local(dx*cs-dy*sn,dy*cs+dx*sn,0.f);
    Vec local_step(0.f,0.f,0.f),world_step(0.f,0.f,0.f);
    motion_polar(local_step,wrap(angle+heading),stride/2.f);
    motion_polar(world_step,heading,stride/2.f);
    local+=local_step;
    Vec world(location.x+world_step.x,location.y+world_step.y,0.f);
    if(!infinite)local_step=local_step*2.f;world_step=world_step*2.f;
    const float half_width=size->x/2.f,half_height=size->y/2.f;
    int total=0;
    for(float at=stride/2.f;at+stride/2.f<=extent;at+=stride,local+=local_step,world+=world_step){
        if(!*boss_touched&&laser_boss_contact(arena,world,!infinite))*boss_touched=1;
        if(-half_width<=local.x&&local.x<=half_width&&-half_height<=local.y&&local.y<=half_height){
            ++total;arena->lasers->grid_y+=laser_contact_value(pace,beam_width,infinite);
        }
    }
    return total;
}
int LaserLineInf::contact10(const Vec *center,const Vec *size,float angle,int,int budget,int *boss_touched){
    return score_contact_samples(center,size,angle,budget,boss_touched,false);
}
int LaserInfiniteInf::contact10(const Vec *center,const Vec *size,float angle,int,int budget,int *boss_touched){
    return score_contact_samples(center,size,angle,budget,boss_touched,true);
}

int LaserLineInf::point_overlap(const Vec *p,float reach) {
    Pair delta{p->x-location.x,p->y-location.y};
    float angle=-heading;
    float sn=wave_sin(angle),cs=wave_cos(angle);
    float u=delta.x*cs-delta.y*sn;
    float v=delta.y*cs+delta.x*sn;
    float left=u-reach,right=u+reach,top=v-reach,bottom=v+reach;
    if(left>extent)return 0;
    if(top>beam_width/2.f)return 0;
    if(right<0.f)return 0;
    int result=0;
    if(!(-beam_width/2.f>bottom))result=2;
    return result;
}
int LaserInfiniteInf::point_overlap(const Vec *p,float r){
    const Pair delta{p->x-location.x,p->y-location.y};
    const float turn=-heading;
    const float sn=wave_sin(turn);
    const float cs=wave_cos(turn);
    float dx=delta.x*cs-delta.y*sn;
    float dy=delta.y*cs+delta.x*sn;
    float left=dx-r;
    float top=dy-r;
    float right=dx+r;
    float bottom=dy+r;
    if(left>extent||top>beam_width/2.f||right<0.f||bottom<-beam_width/2.f)return 0;
    return 2;
}

#include "curve_slot_guard.h"
#include <mutex>
extern "C" {CurveMutexSet curve_slot_mutexes;}
Lock *CurveMutexSet::select(unsigned index){return &entries[index];}
CurveSlotGuard *CurveSlotGuard::acquire(Lock *value){
    held=value;
    if(enter(value))std::_Throw_Cpp_error(5);
    const int depth=value->depth;
    if(depth!=0x7fffffff)return this;
    value->depth=depth-1;
    std::_Throw_Cpp_error(6);
}
void CurveSlotGuard::finish(){leave(held);}
