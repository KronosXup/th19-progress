// Focused client matching the observed input-field flow. Does not implement online transport.
extern "C" __declspec(dllexport) int take_pair(PairStep *pair) {
    FrameInput a{}, b{};
    if (!pair->queues.f_55ea20(0, &a))
        return 0;
    pair->queues.f_55ea20(1, &b);
    pair->submit_pair(a.keys, b.keys);
    return 1;
}
extern "C" __declspec(dllexport) int pair_record(Pair *pair, FrameInput incoming) {
    if (!pair->history.f_4323d0(incoming.frame))
        return 0;
    pair->queues.f_55ead0(1, &incoming);
    incoming.keys = pair->history.f_432400(incoming.frame);
    incoming.flags = (incoming.flags & ~0x780u) | ((unsigned(pair->local) << 7) & 0x780u);
    pair->queues.f_55ead0(0, &incoming);
    return 1;
}
