// Source-level registrations for recovered callbacks. Unassigned callbacks
// remain outside this build's supported input domain.
enum LaunchPattern {
    FirstRegion = 2, FromEmitter = 3, SeekNearest = 5, Track = 10, ScatterTrack = 13, FloorScatter = 9, HalfArc = 6, Aimed = 7, SecondRegion = 12, FifthArc = 14,
    Wide = 15, FourthState = 18, QuarterArc = 22
};
enum UpdatePattern { Pulse = 10 };
constexpr LaunchCatalog recovered_launchers() {
    LaunchCatalog result{};
    result.handlers[4]=&AttackSlot::support_54c2d0;
    result.handlers[8]=&AttackSlot::support_54df00;
    result.handlers[11]=&AttackSlot::support_54b3e0;
    result.handlers[19]=&AttackSlot::support_54ad90;
    result.handlers[21]=&AttackSlot::support_54aca0;
    result.handlers[1] = &AttackSlot::support_54def0;
    result.handlers[SeekNearest] = &AttackSlot::support_54bc00;
    result.handlers[16] = &AttackSlot::support_54b270;
    result.handlers[17] = &AttackSlot::support_54afc0;
    result.handlers[20] = &AttackSlot::support_54acb0;
    result.handlers[Track] = &AttackSlot::support_54b5c0;
    result.handlers[ScatterTrack] = &AttackSlot::support_54b3f0;
    result.handlers[FromEmitter] = &AttackSlot::support_54c430;
    result.handlers[FloorScatter] = &AttackSlot::support_54b7a0;
    result.handlers[FirstRegion] = &AttackSlot::support_54d9e0;
    result.handlers[Aimed] = &AttackSlot::support_54b830;
    result.handlers[SecondRegion] = &AttackSlot::support_54ccf0;
    result.handlers[Wide] = &AttackSlot::support_54b9a0;
    result.handlers[FourthState] = &AttackSlot::support_54d960;
    result.handlers[HalfArc] = &AttackSlot::support_54bb20;
    result.handlers[FifthArc] = &AttackSlot::support_54ba40;
    result.handlers[QuarterArc] = &AttackSlot::support_54aa00;
    return result;
}
constexpr UpdateCatalog recovered_updates() {
    UpdateCatalog result{};
    result.handlers[13] = &AttackSlot::support_54aae0;
    result.handlers[3] = &AttackSlot::support_54c7a0;
    result.handlers[5] = &AttackSlot::support_54c540;
    result.handlers[14] = &AttackSlot::support_54a960;
    result.handlers[4] = &AttackSlot::support_54c080;
    result.handlers[1] = &AttackSlot::support_54dc40;
    result.handlers[9] = &AttackSlot::support_54c830;
    result.handlers[2] = &AttackSlot::support_54d370;
    result.handlers[6] = &AttackSlot::support_54b780;
    result.handlers[7] = &AttackSlot::support_54b750;
    result.handlers[8] = &AttackSlot::support_54b380;
    result.handlers[12] = &AttackSlot::support_54ada0;
    result.handlers[11] = &AttackSlot::support_54adc0;
    result.handlers[Pulse] = &AttackSlot::support_54b0c0;
    return result;
}
extern "C" {
constexpr LaunchCatalog shot_initializers = recovered_launchers();
constexpr UpdateCatalog shot_updates = recovered_updates();
}
