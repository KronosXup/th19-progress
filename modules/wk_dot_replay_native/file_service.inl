#include "file_source.h"
#include "lock_ops.h"
#include <cstring>
#include <cstdlib>
extern "C" {
PackedStore packed_store;
Lock read_guard;

}
