#pragma once
#include <string>
#include <memory_resource>
#include "arena.h"
struct ResourceLog { std::pmr::string text; bool dirty=false; };
static_assert(offsetof(ResourceLog,dirty)==0x1c);
extern "C" {extern ResourceLog resource_log; extern Lock logging_guard;}
__declspec(dllexport) const char *__cdecl report_resource_failure(ResourceLog*,const char*,...);
const char *__cdecl note_resource_failure(ResourceLog*,const char*,...);
