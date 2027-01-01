inline float trail_outward(Rng &stream, float amplitude) {
    return float(stream.next()) / (float(stream.range) - 1.f) * amplitude;
}
inline float trail_centered(Rng &stream, float amplitude) {
    return (float(stream.next()) / (float(stream.range) / 2.f - 1.f) - 1.f) * amplitude;
}
__declspec(dllexport) int __cdecl support_4db170(Object *object) {
    auto *trail = static_cast<Trail *>(object->buffer);
    auto *edge = trail->vertices;
    if (trail->time.current % 4 == 0) {
        for (int i = 15; i > 0; --i)
            trail->points[i] = trail->points[i - 1];
        if (trail->points[0].x >= 3.f)
            trail->points[0].x -= trail_outward(rng4, .1f);
        else if (trail->points[0].x <= 0.f)
            trail->points[0].x += trail_outward(rng4, .1f);
        else
            trail->points[0].x += trail_centered(rng4, .1f);
    }
    const float step = 1.f / 16.f;
    Vec point(0.f, 0.f, 0.f);
    float width = 0.f;
    for (int i = 0; i < 16; ++i) {
        edge->color = 0x80ffffffu;
        edge->position.x = point.x + width;
        edge->position.y = point.y;
        edge->position.z = point.z;
        edge->u = 0.f;
        edge->v = float(i) * step;
        ++edge;
        edge->color = 0x80ffffffu;
        edge->position.x = point.x - width;
        edge->position.y = point.y;
        edge->position.z = point.z;
        edge->u = 1.f;
        edge->v = float(i) * step;
        ++edge;
        if (width < 8.f)
            width += 2.f;
        point += trail->points[i];
    }
    auto *v = trail->vertices;
    v[30].color = 0x00ffffffu;
    v[31].color = 0x00ffffffu;
    v[28].color = 0x50ffffffu;
    v[29].color = 0x50ffffffu;
    v[26].color = 0xb0ffffffu;
    v[0].color = 0x00ffffffu;
    v[1].color = 0x00ffffffu;
    v[15].color = 0x00ffffffu;
    v[10].color = 0x00ffffffu;
    v[24].color = 0x00ffffffu;
    v[3].color = 0x00ffffffu;
    v[12].color = 0x00ffffffu;
    v[27].color = 0x00ffffffu;
    trail->time++;
    return 0;
}
