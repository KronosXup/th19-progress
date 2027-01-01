// The twenty-point contact trace expires earlier and turns without damping.
__declspec(dllexport) int __cdecl support_4dc250(Object *owner) {
    Contact *path = static_cast<Contact *>(owner->buffer);
    const int step = path->time.current;
    if (step >= 20)
        return 1;
    if (path->time.current != path->time.previous) {
        for (int i = 0; i < step; ++i) {
            unsigned char &alpha = path->colors[i].parts.a;
            alpha = alpha < 16 ? 0 : static_cast<unsigned char>(alpha - 16);
        }
        Pair &point = path->points[step];
        const float distance = trail_outward(rng4,8.f) + 1.f;
        const float angle = path->angle;
        point.x = float(runtime_cos(double(angle))*double(distance));
        point.y = float(runtime_sin(double(angle))*double(distance));
        if (step > 0) {
            const Pair &previous = path->points[step-1];
            point.x += previous.x;
            point.y = previous.y + point.y;
        }
        path->angle = wrap(path->angle + trail_centered(rng4,pi));
    }
    path->time++;
    return 0;
}
