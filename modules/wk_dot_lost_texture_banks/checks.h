#pragma once
// No operating-system entry point. A violated compiler guard must stop the CPU probe.
extern "C" {
__declspec(noreturn) void __fastfail(unsigned);
unsigned __security_cookie;
void __fastcall __security_check_cookie(unsigned observed) {
    if (observed != __security_cookie) __fastfail(2);
}
}
