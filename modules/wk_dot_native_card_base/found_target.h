#pragma once
struct ShotEnemy;
struct FoundTarget { unsigned value;
    FoundTarget()=default;
    FoundTarget &operator=(unsigned key){value=key;return *this;}
    operator unsigned() const{return value;}
    FoundTarget &operator=(const ShotEnemy *obj);
    ShotEnemy *support_50d3e0() const; };

