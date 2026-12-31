Enemy::Enemy(){clear_bytes(this,0,sizeof(*this));for(auto &pattern:patterns)pattern.parameter_b=-1;}
