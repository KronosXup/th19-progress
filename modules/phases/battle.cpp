#include "state.h"
#include "creation.inl"
// Narrow inactive-script entry. The full interpreter lives in the jointly compiled forest.
float Object::ancestor_delay() {
    if (parent && !(flags & 256))
        return parent->ancestor_delay();
    return delay;
}
__forceinline int completed(const Object *o) {
    if (o->update || (o->position >= 0 && !(o->flags & 0x200000)))
        Script::unsupported();
    return 0;
}
int Object::advance() {
    float speed = game_speed.rate;
    if (flags & 16)
        game_speed.rate = 1.f;
    float wait = ancestor_delay();
    if (wait > 0) {
        float scaled = speed - ancestor_delay() * speed;
        game_speed.rate = scaled < 0 ? 0 : scaled;
    }
    int result = completed(this);
    game_speed.rate = speed;
    return result;
}
#include "life.inl"
#include "phase_steps.inl"
