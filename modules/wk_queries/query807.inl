__declspec(dllexport) bool f_412dd0() {
    return condition_store->current.lookup()->number()<=1;
}
__declspec(dllexport) bool f_412df0() {
    return condition_store->current.available() && condition_store->current.lookup()->number()>1;
}
__declspec(dllexport) bool f_412e30() {
    return !condition_store->current.available() || condition_store->current.lookup()->number()<=1;
}
