int *Object::support_4c1400(int *value, unsigned short mask, unsigned bit) {
    // All known integer destinations use mask bit zero.
    if (mask & (1u << bit)) {
        switch (*value) {
        case 10000:
            return &integers[0];
        case 10001:
            return &integers[1];
        case 10002:
            return &integers[2];
        case 10003:
            return &integers[3];
        case 10008:
            return &a0;
        case 10009:
            return &a1;
        case 10029:
            return &modulus;
        }
    }
    return value;
}
float *Object::support_4c14c0(float *value, unsigned short mask, unsigned bit) {
    // Bit number in the instruction mask, supplied by the interpreter in the range 0 through 31.
    if (mask & (1u << bit)) {
        switch (int(*value)) {
        case 10004:
            return &values[0];
        case 10005:
            return &values[1];
        case 10006:
            return &values[2];
        case 10007:
            return &values[3];
        case 10013:
            return &pos.x;
        case 10014:
            return &pos.y;
        case 10015:
            return &pos.z;
        case 10023:
            return &angle.x;
        case 10024:
            return &angle.y;
        case 10025:
            return &angle.z;
        case 10033:
            return &extra.x;
        case 10034:
            return &extra.y;
        case 10035:
            return &extra.z;
        case 10027:
            return &range_0;
        case 10028:
            return &range_1;
        }
    }
    return value;
}
int Object::support_4c1600(int code) {
    switch (code) {
    case 10000:
        return integers[0];
    case 10001:
        return integers[1];
    case 10002:
        return integers[2];
    case 10003:
        return integers[3];
    case 10004:
        return int(values[0]);
    case 10005:
        return int(values[1]);
    case 10006:
        return int(values[2]);
    case 10007:
        return int(values[3]);
    case 10033:
        return int(extra.x);
    case 10034:
        return int(extra.y);
    case 10035:
        return int(extra.z);
    case 10008:
        return a0;
    case 10009:
        return a1;
    case 10027:
        return int(range_0);
    case 10028:
        return int(range_1);
    case 10029:
        return modulus;
    case 10022:
        return int(rng4.bounded(unsigned(modulus)));
    }
    return code;
}
float Object::support_4c1760(float value) {
    switch (int(value)) {
    case 10000:
        return float(integers[0]);
    case 10001:
        return float(integers[1]);
    case 10002:
        return float(integers[2]);
    case 10003:
        return float(integers[3]);
    case 10004:
        return values[0];
    case 10005:
        return values[1];
    case 10006:
        return values[2];
    case 10007:
        return values[3];
    case 10033:
        return extra.x;
    case 10034:
        return extra.y;
    case 10035:
        return extra.z;
    case 10008:
        return float(a0);
    case 10009:
        return float(a1);
    case 10011:
        return rng4.scaled(range_0);
    case 10012:
        return rng4.symmetric(range_0);
    case 10010:
        return rng4.symmetric(range_1);
    case 10013:
        return pos.x;
    case 10014:
        return pos.y;
    case 10015:
        return pos.z;
    case 10023:
        return angle.x;
    case 10024:
        return angle.y;
    case 10025:
        return angle.z;
    case 10026:
        return support_404ae0()->z;
    case 10016:
        return view.offset.x + view.origin.x;
    case 10017:
        return view.offset.y + view.origin.y;
    case 10018:
        return view.offset.z + view.origin.z;
    case 10019:
        return view.direction.x;
    case 10020:
        return view.direction.y;
    case 10021:
        return view.direction.z;
    case 10027:
        return range_0;
    case 10028:
        return range_1;
    case 10029:
        return float(modulus);
    case 10022:
        return float(rng4.next());
    case 10031:
        return rng1.scaled(range_0);
    case 10032:
        return rng1.symmetric(range_0);
    case 10030:
        return rng1.symmetric(range_1);
    }
    return value;
}

extern "C" __declspec(dllexport) int *integer_target(Object *o, int *v, unsigned short m) {
    return o->support_4c1400(v, m, 0);
}
