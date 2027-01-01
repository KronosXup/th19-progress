#include "vars.h"
#include "arena.h"
#include "creation_lock.h"
#include "flight_image.h"
// The animation owner uses the same ordinary allocation lock and actual record layout.
void FlightImage::release_owned() {
    void *block=buffer;
    if(block){CreationLock hold(allocation_guard);release(block);}
    buffer=nullptr;
    size=0;
    handle.v=0;
    position=-1;
    // A nonempty deferred list is a nonreturning path in the observed original.
    if(deferred)for(;;){}
}
