#pragma once
#include <string>
#include <memory_resource>
#include "arena.h"
struct ResourceLog { std::pmr::string text; bool dirty; };
static_assert(__builtin_offsetof(ResourceLog,dirty)==0x1c);
extern "C" {extern ResourceLog resource_log; extern Lock logging_guard; }
const char *__cdecl report_resource_failure(ResourceLog*,const char*,...);
const char *__cdecl note_resource_failure(ResourceLog*,const char*,...);
