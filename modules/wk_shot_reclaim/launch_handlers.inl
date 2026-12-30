// Source-level registrations for recovered callbacks. Unassigned callbacks
// remain outside this build's supported input domain.
enum LaunchPattern {
    FirstRegion = 2, HalfArc = 6, Aimed = 7, SecondRegion = 12, FifthArc = 14,
    Wide = 15, FourthState = 18, QuarterArc = 22
};
enum UpdatePattern { Pulse = 10 };
constexpr LaunchCatalog recovered_launchers() {
    LaunchCatalog result{};
    result.handlers[FirstRegion] = &AttackSlot::f_54d9e0;
    result.handlers[Aimed] = &AttackSlot::f_54b830;
    result.handlers[SecondRegion] = &AttackSlot::f_54ccf0;
    result.handlers[Wide] = &AttackSlot::f_54b9a0;
    result.handlers[FourthState] = &AttackSlot::f_54d960;
    result.handlers[HalfArc] = &AttackSlot::f_54bb20;
    result.handlers[FifthArc] = &AttackSlot::f_54ba40;
    result.handlers[QuarterArc] = &AttackSlot::f_54aa00;
    return result;
}
constexpr UpdateCatalog recovered_updates() {
    UpdateCatalog result{};
    result.handlers[Pulse] = &AttackSlot::f_54b0c0;
    return result;
}
extern "C" {
constexpr LaunchCatalog shot_initializers = recovered_launchers();
constexpr UpdateCatalog shot_updates = recovered_updates();
}
