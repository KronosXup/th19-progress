int InputMask::f_401a60(unsigned mask) const {
    return ((common & mask) || (first & mask)) ? 1 : 0;
}
int InputMask::f_40a470(unsigned mask) const {
    return ((common & mask) || (second & mask)) ? 1 : 0;
}

// The list must leave at least one reachable option open. Exclusions are rechecked
// from the start after a change, including when the position wraps.
int Selection::f_40a670(int target) {
    if (count != 0) {
        if (target >= count) target = count - 1;
        else if (target < 0) target = 0;
        position = target;
    check_selection:
        for (int i = 0; i < excluded_count; ++i) {
            if (excluded[i] == position) {
                if (++position >= count) position = 0;
                goto check_selection;
            }
        }
    } else {
        position = target;
    }
    return position;
}

int Selection::f_4d4fa0(int step) {
    if (count <= 0) return position;
advance:
    position = int(unsigned(position) + unsigned(step));
    while (position >= count) {
        if (wrap) position -= count;
        else position = count - 1;
    }
    while (position < 0) {
        if (wrap) position += count;
        else position = 0;
    }
    for (int i = 0; i < excluded_count; ++i) {
        if (excluded[i] == position) goto advance;
    }
    return position;
}

void Selection::f_4d5040() {
    --depth;
    if (depth < 0) {
        depth = 0;
        position = 0;
    } else {
        position = saved_position[depth];
        count = saved_count[depth];
    }
    excluded_count = 0;
}

void Selection::f_4d5090() {
    saved_position[depth] = position;
    saved_count[depth] = count;
    ++depth;
    excluded_count = 0;
    if (depth >= 16) depth = 15;
}
