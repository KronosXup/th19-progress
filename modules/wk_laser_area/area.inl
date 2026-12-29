    __declspec(noinline) int f_530180(const Vec *point, float a, float b, float c, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact15(point, a, b, c, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int f_530250(const Vec *point, float a, float b, float c, int n, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact16(point, a, b, c, n, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int f_530320(const Vec *point, float a, float b, int n, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact13(point, a, b, n, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int rectangle(const Vec *point, const Vec *size, float angle, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        dimensions = *size;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1 && (laser->field & 1))
                total += laser->contact11(point, size, angle, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
