int MenuControls::active(unsigned mask) const {
    return ((pressed & mask) || (held & mask)) ? 1 : 0;
}
void OptionClock::set(int n) { set_clock(*this,n); }
int OptionClock::pulse(int period) const {
    return current!=previous && current%period==0;
}
template <class Clock> inline void apply_step(Clock& clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}
void OptionClock::operator++(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s) {
        if (*s > 0.99f && *s < 1.01f) {
            current = int(unsigned(current) + 1u);
            fraction += 1.0f;
        } else {
            apply_step(*this, *s, fraction);
        }
        return;
    }
    current = int(unsigned(current) + 1u);
    fraction += 1.0f;
}
void OptionClock::operator--(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        float d = *s * -1.0f;
        fraction = d + fraction;
        current = int(fraction);
    } else {
        fraction -= 1.0f;
        current = int(fraction);
    }
}
void MenuAudio::request(int id,int parameter) {
    const int lifetime=option_sounds[id].lifetime;
    int index=0;
    for(auto &row:requests) {
        if(row.id<0)break;
        if(row.id==id) {
            if(row.count<=59) { row.values[row.count]=parameter; ++row.count; }
            return;
        }
        ++index;
    }
    if(index>=12)return;
    if(unsigned(index)>=12)reject_sound_index();
    AudioRequest &row=requests[index];
    row.id=id;
    row.values[0]=parameter;
    row.count=1;
    channels[id].lifetime=lifetime;
}
void OptionTaskInf::change_phase(int value) {
    phase=value;
    set_clock(first,0);
}
void update_volume() {
    mixer.music=configuration_record.music;
    menu_audio.notify(8,0,volume_command);
    mixer.effects=configuration_record.effects;
    const float normalized=float(mixer.music)/100.f;
    if (mixer.effects) {
        const float diff=1.f-normalized;
        const float square=diff*diff;
        mixer.attenuation=-5000-int((1.f-square*square)*-5000.f);
    }else mixer.attenuation=-10000;
}
inline void DisplayFlags::back() {
    switch(mode) {
        case 3:mode=0;break;
        case 4:mode=1;break;
        case 5:case 6:case 7:mode=2;break;
        case 0: case 1: case 2: mode=9; break;
        case 9:mode=8;break;
        case 8:
            switch(configuration_record.preferred_mode) {
                case 0:mode=3;break;
                case 1:mode=4;break;
                case 3:mode=6;break;
                case 4:mode=7;break;
                case 2:case 5:mode=5;break;
            }
            break;
    }
}
inline void DisplayFlags::forward() {
    switch(mode) {
        case 3:case 4:case 5:case 6:case 7:mode=8;break;
        case 8:mode=9;break;
        case 9:
            switch(configuration_record.preferred_mode) {
                case 0:mode=0;break;
                case 1:mode=1;break;
                case 2:case 3:case 4:case 5:mode=2;break;
            }
            break;
        case 0:mode=3;break;
        case 1:mode=4;break;
        case 2:
            switch(configuration_record.preferred_mode) {
                case 0:mode=3;break;
                case 1:mode=4;break;
                case 3:mode=6;break;
                case 4:mode=7;break;
                case 2:case 5:mode=5;break;
            }
            break;
    }
}
int OptionTaskInf::update_menu() {
    if(menu_blocked)return 1;
    switch(phase) {
        case 0:
            choice.count=6;
            choice.select(0);
            change_phase(1);
            [[fallthrough]];
        case 1:
            if(first.current>6)change_phase(2);
            break;
        case 2:
            choice.other=choice.position;
            if(option_controls) {
                if(option_controls->active(0x10))choice.move(-1);
                if(option_controls->active(0x20))choice.move(1);
            }
            if(choice.other!=choice.position) {
                menu_audio.request(10,0);
                second.set(8);
            }
            if(choice.position==2 && first.pulse(60))
                menu_audio.request(2,0);
            if(active(0x40)) {
                switch(choice.position) {
                    case 0:
                        display_effect(9,10,0,0,0,103,2);
                        phase=4;
                        first.set(0);
                        display_flags.back();
                        break;
                    case 1:
                        if(configuration_record.music<5)configuration_record.music=0;
                        else configuration_record.music-=5;
                        update_volume();
                        break;
                    case 2:
                        if(configuration_record.effects<5)configuration_record.effects=0;
                        else configuration_record.effects-=5;
                        update_volume();
                        break;
                }
            }
            if(active(0x80)) {
                switch(choice.position) {
                    case 0:
                        display_effect(9,10,0,0,0,103,2);
                        phase=4;
                        first.set(0);
                        display_flags.forward();
                        break;
                    case 1:
                        configuration_record.music+=5;
                        if(configuration_record.music>100)configuration_record.music=100;
                        update_volume();
                        break;
                    case 2:
                        configuration_record.effects+=5;
                        if(configuration_record.effects>100)configuration_record.effects=100;
                        update_volume();
                        break;
                }
            }
            if(pressed(0x106)) {
                if(choice.position==5)goto close;
                choice.select(5);
            }
            if(close_on_cancel && pressed(0x100))goto close;
            if(pressed(0x80001)) {
                switch(choice.position) {
                    case 3:
                        first.set(0);
                        phase=3;
                        third.set(30);
                        menu_audio.request(7,0);
                        break;
                    case 4:
                        configuration_record.music=100;
                        configuration_record.effects=80;
                        menu_audio.request(7,0);
                        break;
                    case 5:
                    close:
                        menu_audio.request(9,0);
                        change_phase(5);
                        break;
                }
            }
            break;
        case 4:
            if(first.current>3) {
                display_flags.changed=1;
                phase=2;
                first.set(0);
            }
            break;
        case 3:
            if(first.current>30 && choice.position==3) {
                enter_key_settings(&position);
                phase=0;
            }
            break;
        case 5:
            if(first.current>=10) {
                write_configuration_at_directory(&configuration_record);
                release_option(this);
                return 1;
            }
            break;
    }
    first++;
    if(second.current>0)second--;
    if(third.current>0)third--;
    return 1;
}
