#pragma once
#include <cstring>

namespace cold {
inline void clock(Clock &c) {
    c.previous=0; c.current=0; c.fraction=0; c.slot=0; c.flags=0;
}
inline void vector(Vec &v) { v.x=0; v.y=0; v.z=0; }
inline void pair(Pair &p) { p.x=0; p.y=0; }
template<class T> void transition(Tween<T> &t) {
    t.first={}; t.last={}; t.a={}; t.b={}; t.current={};
    clock(t.time); t.frames=0; t.method=0;
}
template<class T> inline void scalar(Tween<T>&t) {
    t.time.previous=0;t.time.current=0;t.time.fraction=0;t.time.slot=0;
    t.first={};t.last={};t.a={};t.b={};t.current={};t.time.flags=0;t.frames=0;t.method=0;
}
inline void link(Link &l) {
    l.object=nullptr; l.edges.next=nullptr; l.edges.prev=nullptr; l.owner=nullptr;
}
}

