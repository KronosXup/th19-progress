// Mirror the observed client domains. No linked entry point is supplied by a probe.
extern "C" __declspec(dllexport) int laser_contact15(LaserController *list, const Vec *p, float a, float b, float c) {
    return list->f_530180(p, a, b, c, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact16(LaserController *list, const Vec *p, float a, float b, float c) {
    return list->f_530250(p, a, b, c, 5, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact13(LaserController *list, const Vec *p, float a, float b, int count) {
    return list->f_530320(p, a, b, count, 0, 1);
}
extern "C" __declspec(dllexport) int laser_rectangle(LaserController *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}
