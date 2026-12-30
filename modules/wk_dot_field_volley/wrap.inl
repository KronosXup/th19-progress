constexpr float pi = 3.1415927410125732f;
__forceinline float wrap(float v) {
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * 2.f;
            if (i++ > 32) {
                break;
            }
        } while (v < -pi);
    }
    return v;
}
