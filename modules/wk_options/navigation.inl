int NoticeSelection::select(int target) {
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

int NoticeSelection::move(int step) {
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

