struct MatchScore {
    static __forceinline const int &interval(const int &v, const int &l, const int &h) {
        const int &q = v < l ? l : v;
        return h < v ? h : q;
    }
    unsigned __int64 points;
    u8 other[0x190 - 8];
    int level, mode;
    int misc[2], bonus, other_rate, maximum;
    __forceinline int level_value() { return level = bounds::clamp(level, 0, 99999); }
    __forceinline int mode_value() { return mode = bounds::clamp(mode, 0, 3); }
    __forceinline int bonus_value() { return bonus = interval(bonus, 0, int(maximum)); }
    __declspec(noinline) float f_42fb80();
};
