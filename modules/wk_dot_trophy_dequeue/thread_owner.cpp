#include "vars.h"
#include "lock_ops.h"
extern "C" { extern Lock capture_guard; }
void ThreadOwner::detachIfJoinable() {
    std::lock_guard<Lock> lock(capture_guard);
    if(worker.joinable())worker.detach();
}
void ThreadOwner::stopDetached() {
    std::lock_guard<Lock> lock(capture_guard);
    stopping=1;
    detachIfJoinable();
}
void ThreadOwner::stopAndJoin() {
    std::lock_guard<Lock> lock(capture_guard);
    stopping=1;
    if(worker.joinable())worker.join();
}
