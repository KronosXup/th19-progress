// The bright core is rebuilt every frame; the centerline turns on alternate ticks.
__declspec(dllexport) int __cdecl support_4dc6d0(Object *o) {
    auto *trail=static_cast<Burst*>(o->buffer);
    if((trail->time.current & 1)==0) {
        for(int i=39;i>0;--i) trail->points[i]=trail->points[i-1];
        const float degree=pi/180.f;
        if (trail->velocity>=degree*30.f) trail->velocity-=trail_outward(rng4,degree);
        else if (trail->velocity<=degree*10.f) trail->velocity+=trail_outward(rng4,degree);
        else trail->velocity+=trail_centered(rng4,degree)*2.f;
        trail->velocity+=trail->offset;
        const double a=trail->velocity;
        trail->points[0].x=-float(runtime_sin(a)*4.);
        trail->points[0].z=float(runtime_cos(a)*4.);
    }
    Vec center(0.f,0.f,-200.f);
    float radius=8.f;
    TrailVertex *edge=trail->vertices;
    for (int i=0;i<40;++i) {
        edge->color=0x80ffffffu;
        edge->position.x=center.x+radius;
        edge->position.y=center.y;
        edge->position.z=center.z;
        edge->u=0.f;
        edge->v=float(i)*(1.f/40.f);
        ++edge;
        edge->color=0x80ffffffu;
        edge->position.x=center.x-radius;
        edge->position.y=center.y;
        edge->position.z=center.z;
        edge->u=1.f;
        edge->v=float(i)*(1.f/40.f);
        ++edge;
        if(radius<8.f)radius+=2.f;
        center+=trail->points[i];
    }
    trail->time++;
    return 0;
}
