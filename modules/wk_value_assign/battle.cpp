#include "bounded.h"
#include "fields.h"
#include "menu807.inl"
#include "navigation.inl"

// Separate structural views preserve different bounds even when two owners have the same offset.
// Fields before the counter are never read. No assumption about the total owner size is necessary.
template<unsigned Offset, int Lower, int Upper>
struct LimitedWord {
    unsigned char prefix[Offset];
    int value;
    inline int normalize() {
        return value = bounds::clamp(value, Lower, Upper);
    }
    inline int add(int delta) {
        value = int(unsigned(value) + unsigned(delta));
        return normalize();
    }
};

struct Value_407c90 : LimitedWord<0x9ec, 0, 999> {
    __declspec(dllexport) int f_407c90() { return normalize(); }
};
struct Value_40a540 : LimitedWord<0x194, 0, 3> {
    __declspec(dllexport) int f_40a540() { return normalize(); }
};
struct Value_40a5f0 : LimitedWord<0x94, 0, 200> {
    __declspec(dllexport) int f_40a5f0() { return normalize(); }
};
struct Value_40a630 : LimitedWord<0x94, 0, 200> {
    __declspec(dllexport) int f_40a630(int x) { value = x; return normalize(); }
};
struct Value_40b2c0 : LimitedWord<0x38, 0, 7> {
    __declspec(dllexport) int f_40b2c0(int delta) { return add(delta); }
};
struct Value_40b3a0 : LimitedWord<0x3c, 0, 7> {
    __declspec(dllexport) int f_40b3a0(int) { return add(1); }
};
struct Value_40b590 : LimitedWord<0x74, 0, 7> {
    __declspec(dllexport) int f_40b590() { return normalize(); }
};
struct Value_40b5d0 : LimitedWord<0x68, 0, 10> {
    __declspec(dllexport) int f_40b5d0() { return normalize(); }
};
struct Value_40b620 : LimitedWord<0x38, 0, 7> {
    __declspec(dllexport) int f_40b620() { return normalize(); }
};
struct Value_40b660 : LimitedWord<0x3c, 0, 7> {
    __declspec(dllexport) int f_40b660() { return normalize(); }
};
struct Value_40b6a0 : LimitedWord<0x34, 0, 2500> {
    __declspec(dllexport) int f_40b6a0() { return normalize(); }
};
struct Value_40b6e0 : LimitedWord<0x30, 0, 2500> {
    __declspec(dllexport) int f_40b6e0() { return normalize(); }
};
struct Value_40b720 : LimitedWord<0x2c, 0, 2500> {
    __declspec(dllexport) int f_40b720() { return normalize(); }
};
struct Value_40b760 : LimitedWord<0x28, 0, 2500> {
    __declspec(dllexport) int f_40b760() { return normalize(); }
};
struct Value_40b7a0 : LimitedWord<0x24, 0, 2500> {
    __declspec(dllexport) int f_40b7a0() { return normalize(); }
};
struct Value_40b870 : LimitedWord<0xc, 0, 19> {
    __declspec(dllexport) int f_40b870() { return normalize(); }
};
struct Value_40e4d0 : LimitedWord<0x190, 0, 99999> {
    __declspec(dllexport) int f_40e4d0() { return normalize(); }
};
struct Value_40e510 : LimitedWord<0x1b0, 0, 99999> {
    __declspec(dllexport) int f_40e510() { return normalize(); }
};
struct Value_40e9e0 : LimitedWord<0x4, 0, 1000> {
    __declspec(dllexport) int f_40e9e0(int) { return add(1); }
};
struct Value_40ea20 : LimitedWord<0x8, 0, 10000> {
    __declspec(dllexport) int f_40ea20() { return normalize(); }
};
struct Value_40eb70 : LimitedWord<0x9c0, 0, 999> {
    __declspec(dllexport) int f_40eb70() { return normalize(); }
};
struct Value_40ef80 : LimitedWord<0xa00, -1, 9999> {
    __declspec(dllexport) int f_40ef80() { return normalize(); }
};
struct Value_40efc0 : LimitedWord<0x18, 0, 400> {
    __declspec(dllexport) int f_40efc0() { return normalize(); }
};
struct Value_40f150 : LimitedWord<0x9d4, 0, 99999> {
    __declspec(dllexport) int f_40f150(int) { return add(1); }
};
struct Value_40f1a0 : LimitedWord<0x9d8, 0, 99999> {
    __declspec(dllexport) int f_40f1a0(int x) { value = x; return normalize(); }
};
struct Value_40fa90 : LimitedWord<0x7c, 0, 999999> {
    __declspec(dllexport) int f_40fa90(int delta) { return add(delta); }
};
struct Value_40fad0 : LimitedWord<0x78, 0, 999999> {
    __declspec(dllexport) int f_40fad0(int delta) { return add(delta); }
};
struct Value_412bd0 : LimitedWord<0x8, 0, 2> {
    __declspec(dllexport) int f_412bd0() { return normalize(); }
};
struct Value_412c10 : LimitedWord<0xa60, 0, 356400> {
    __declspec(dllexport) int f_412c10() { return normalize(); }
};
struct Value_412c50 : LimitedWord<0xa5c, 0, 356400> {
    __declspec(dllexport) int f_412c50() { return normalize(); }
};
struct Value_412c90 : LimitedWord<0x54, -1, 7> {
    __declspec(dllexport) int f_412c90() { return normalize(); }
};
struct Value_412cd0 : LimitedWord<0xbc, 0, 9> {
    __declspec(dllexport) int f_412cd0() { return normalize(); }
};
struct Value_412d10 : LimitedWord<0x58, 0, 7> {
    __declspec(dllexport) int f_412d10() { return normalize(); }
};
struct Value_412d50 : LimitedWord<0xc, 0, 19> {
    __declspec(dllexport) int f_412d50(int x) { value = x; return normalize(); }
};
struct Value_414960 : LimitedWord<0x198, 0, 4> {
    __declspec(dllexport) int f_414960() { return normalize(); }
};
struct Value_430300 : LimitedWord<0x1b0, 0, 99999> {
    __declspec(dllexport) int f_430300(int x) { value = x; return normalize(); }
};
struct Value_431570 : LimitedWord<0x198, 0, 4> {
    __declspec(dllexport) int f_431570(int x) { value = x; return normalize(); }
};

#include "pool807.inl"

#include "tagged807.inl"

#include "fluent807.inl"

#include "assign.inl"
#include "scalars.inl"
