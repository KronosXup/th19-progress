int Bank::installText(TextSprite* o,int n){
 if(!entryCount)return -1;
 o->index=n;const Entry &entry=entries[n];
 o->x0=o->x0_copy=entry.x0;o->x1=o->x1_copy=entry.x1;
 o->y0=o->y0_copy=entry.y0;o->y1=o->y1_copy=entry.y1;
 o->width=entry.w;o->height=entry.h;
 o->base=identity;o->scaled=identity;
 o->base.element[0]=o->width/256.f;o->base.element[5]=o->height/256.f;
 o->scaled.element[0]=o->width/entry.width*entry.scale_u;
 o->scaled.element[5]=o->height/entry.height*entry.scale_v;
 o->rendered=o->base;return 0;
}
void TextSprite::reset(){
    stretch = {1.f, 1.f}; secondary = {1.f, 1.f};pivot = {1.f, 1.f};base = identity;
    blue = green = red = alpha_value = 255;range_0 = 1.f;range_1 = 3.1415927410125732f;modulus = 65536;
    parent = nullptr;related = nullptr;switches={};post=0;update=0;
    switches.active=1;switches.visible=1;switches.stop_when_paused=1;
    main.current=0;main.previous=-999999;main.fraction=0;age.current=0;age.previous=-999999;age.fraction=0;
    prepare=0;on_draw=0;on_delete=0;on_signal=0;on_hit=0;callback=0;state=0;
    node.initialize(this);selected.initialize(this);other_node.initialize(this);children.initialize(this);sibling.initialize(this);
}
static __forceinline float *get_scale() { return &text_scale; }
void Graphics::f_401ae0(int n) {
    selected = &views[n];
    project_view(selected, &selected->active);
    f_535a50(selected);
    device->SetViewport(&selected->main);
    animation->offset_x = float(selected->field_x);
    animation->offset_y = float(selected->field_y);
    animation->width = selected->sub_width;
    animation->height = selected->sub_height;
    selection = 0;
}
__declspec(noinline) void f_4e5640(MessagePoint *point, int index, const Choice *items, int tick,
                                   int offset) {
    for (int j = 0; j < items->length; ++j)
        if (items->rows[j] == index) {
            notifications->color = 0xff808080;
            notifications->shadow = 0x40ffffff;
            return;
        }
    if (items->current == index) {
        if (!tick) {
            notifications->shadow = 0xff000000;
            notifications->color = 0xffffff80;
        } else if (tick % 4 < 2) {
            notifications->color = 0xff000000;
            notifications->shadow = 0xffffff80;
        } else {
            notifications->shadow = 0xffffffff;
            notifications->color = 0xffffff80;
        }
        if (offset > 0) {
            float delta = displacement[offset].x;
            point->x = delta / 2.f + point->x;
            point->y = delta / 2.f + point->y;
        }
    } else {
        notifications->color = 0xff808060;
        notifications->shadow = 0xff404040;
        return;
    }
}
extern "C" __declspec(dllexport) void select_line(MessagePoint *position, int n, const Choice *s, int time,
                                                  int displace) {
    f_4e5640(position, n, s, time, displace);
}
void Notifications::f_4e5750() {
    int live = 0;
    int end = count > 320 ? 320 : count;
    for (int j = 0; j < end; ++j) {
        if (--messages[j].lifetime < 0)
            continue;
        if (live != j)
            messages[live] = messages[j];
        ++live;
    }
    count = live;
}
void Notifications::f_4e6c30(const MessagePoint *point, const char *text) {
    if (count >= 320)
        return;
    auto &message = messages[count++];
    text_copy(message.text, 256, text);
    message.position = *point;
    const float factor = *get_scale();
    message.position.x = factor * message.position.x;
    message.position.y = factor * message.position.y;
    message.position.z = factor * message.position.z;
    message.layer = layer;
    message.color = color;
    message.first = first;
    message.second = second;
    message.scale = scale;
    message.type = type;
    message.style = style;
    message.lifetime = lifetime;
    message.p1 = p1;
    message.p2 = p2;
    message.mask = mask;
}
int Notifications::f_4e6b60(int which) {
    int left = count > 320 ? 320 : count;
    auto *p = messages;
    for (; left > 0; --left, ++p)
        if (p->layer == which)
            submit(p);
    animation->flush();
    graphics.f_401ae0(2);
    return 1;
}
__forceinline int Notifications::overlay() {
    graphics.f_401ae0(0);
    animation->f_4ca360();
    sprites[0].switches.viewport = 2;
    f_4e6b60(1);
    sprites[0].switches.viewport = 0;
    animation->f_4ca360();
    graphics.f_401ae0(2);
    return 1;
}
int Notifications::f_4e5800() { return overlay(); }
__declspec(dllexport) int __cdecl f_4e6d60(Notifications *n) {
    graphics.f_401ae0(2);
    return n->f_4e6b60(4);
}
__declspec(dllexport) int __cdecl f_4e6d80(Notifications *n) {
    graphics.f_401ae0(2);
    return n->f_4e6b60(3);
}
__declspec(dllexport) int __cdecl f_4e6da0(Notifications *n) {
    graphics.selected = &graphics.views[2];
    project_view(graphics.selected, &graphics.selected->alt);
    f_535a50(graphics.selected);
    graphics.device->SetViewport(&graphics.selected->alt);
    animation->offset_x = float(graphics.selected->field_x) + (296.f / 2.f + 16.f - 320.f);
    animation->offset_y = float(graphics.selected->field_y);
    animation->width = graphics.selected->width;
    animation->height = graphics.selected->height;
    graphics.selection = 0;
    int value = n->f_4e6b60(2);
    graphics.f_401ae0(2);
    return value;
}
__declspec(dllexport) int __cdecl f_4e6e90(Notifications *n) { return n->overlay(); }
__declspec(dllexport) int __cdecl f_4e6ef0(Notifications *n) { return n->f_4e6b60(0); }
__declspec(dllexport) int __cdecl f_4e6f00(Notifications *n) {
    n->f_4e5750();
    ++n->epoch;
    return 1;
}

extern void resetText(TextSprite *);
int Notifications::f_4e7430(){
 const char* name= text_scale<=1.1f?font640:(text_scale<=1.6f?font960:font1280);
 font=loadTextBank(2,name);
 if(!font){reportAsset(&assetError,brokenFont);return -1;}
{auto *j=createTextJob(f_4e6f00);j->flags&=~2u;j->receiver=this;insertTextUpdate(j,8);updateHook=j;}
{auto *j=createTextJob(f_4e6ef0);j->flags&=~2u;j->receiver=this;insertTextDraw(j,100);primaryHook=j;}
{auto *j=createTextJob(f_4e6e90);j->flags&=~2u;j->receiver=this;insertTextDraw(j,59);extra[0]=j;}
{auto *j=createTextJob(f_4e6da0);j->flags&=~2u;j->receiver=this;insertTextDraw(j,82);extra[1]=j;}
{auto *j=createTextJob(f_4e6d80);j->flags&=~2u;j->receiver=this;insertTextDraw(j,73);extra[2]=j;}
auto *drawHud=createTextJob(f_4e6d60);drawHud->flags&=~2u;drawHud->receiver=this;insertTextDraw(drawHud,83);
 Bank& primaryFont=*font;
 extra[3]=drawHud;
 auto& primary=sprites[0];primary.reset();primary.file=primaryFont.number;primaryFont.installText(&primary,0);
{auto*b=font;auto &s=sprites[1];s.reset();s.file=b->number;b->installText(&s,98);}
return 0;}
template<bool Drawing> inline int attachText(TaskChains *manager,HookTicket*t,int priority){
 int result=0;
 if(t->onAdd){result=t->onAdd(t->receiver);t->onAdd=nullptr;}
 if(lockText(&textTaskLock))taskError(5);
 if(textTaskLock.depth==0x7fffffff){--textTaskLock.depth;taskError(6);}
 t->priority=priority;
 auto*p=Drawing?&manager->draw.link:&manager->update.link;
 while(p->next&&p->next->ticket->priority<priority)p=p->next;
 p->insertAfter(&t->link);unlockText(&textTaskLock);return result;
}
extern "C" {
__declspec(dllexport) int __stdcall insertTextUpdate(HookTicket*q,int p){return attachText<false>(textTaskChains,q,p);}
__declspec(dllexport) int __stdcall insertTextDraw(HookTicket*q,int p){return attachText<true>(textTaskChains,q,p);}
}
