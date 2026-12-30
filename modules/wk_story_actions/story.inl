// Timed story attacks use side 1, including the controller's own target checks.
struct StoryState {
    virtual void reserved0() = 0;
    virtual void update() = 0;
    int phase;
    int clock;

    inline int current_phase() {
        return phase = bounds::clamp(phase, 0, 1000);
    }
    inline int read_clock() {
        return clock = bounds::clamp(clock, 0, 10000);
    }
    int operator++(int);
    __declspec(dllexport) int elapsed();
};
static_assert(__builtin_offsetof(StoryState, phase) == 4 &&
              __builtin_offsetof(StoryState, clock) == 8 &&
              __builtin_offsetof(StoryProgress, rank) == 0x190 &&
              __builtin_offsetof(Statistics, extra) == 0x38 &&
              __builtin_offsetof(Side, source) == 0x38);

int StoryState::operator++(int) {
    phase = int(unsigned(phase) + 1u);
    return current_phase();
}
int StoryState::elapsed() { return read_clock(); }
int StoryProgress::difficulty() { return rank = bounds::clamp(rank, 0, 99999); }
int Statistics::add_extra(int amount) { return increase_extra(amount); }

struct Stage1Story : StoryState {
    __declspec(dllexport) void f_4f8720();
};
void Stage1Story::f_4f8720() {
    switch (current_phase()) {
    case 0:
        if (read_clock() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (read_clock() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 2:
        if (read_clock() >= 400 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(1);
        }
        break;
    case 3:
        if (read_clock() >= 200 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(2);
                break;
            case 1:
                sides[1].source->f_50e740(3);
                break;
            case 2:
                sides[1].source->f_50e740(4);
                break;
            case 3:
                sides[1].source->f_50e740(6);
                break;
            }
        }
        break;
    }
}

struct Stage2Story : StoryState {
    __declspec(dllexport) void f_4f83e0();
};
void Stage2Story::f_4f83e0() {
    switch (current_phase()) {
    case 0:
        if (read_clock() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (read_clock() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].info->increase_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 2:
        if (read_clock() >= 500 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(2);
        }
        break;
    case 3:
        if (read_clock() >= 400 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(3);
                break;
            case 1:
                sides[1].source->f_50e740(4);
                break;
            case 2:
                sides[1].source->f_50e740(5);
                break;
            case 3:
                sides[1].source->f_50e740(7);
                break;
            }
        }
        break;
    }
}

struct Stage3Story : StoryState {
    __declspec(dllexport) void f_4f8160();
};
void Stage3Story::f_4f8160() {
    switch (current_phase()) {
    case 0:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 2:
        if (elapsed() >= 500 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(2);
        }
        break;
    case 3:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 4:
        if (elapsed() >= 600 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(4);
                break;
            case 1:
                sides[1].source->f_50e740(5);
                break;
            case 2:
                sides[1].source->f_50e740(6);
                break;
            case 3:
                sides[1].source->f_50e740(8);
                break;
            }
        }
        break;
    }
}

struct Stage4Story : StoryState {
    __declspec(dllexport) void f_4f7e80();
};
void Stage4Story::f_4f7e80() {
    switch (current_phase()) {
    case 0:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (elapsed() >= 350) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 2:
        if (elapsed() >= 500 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(1);
        }
        break;
    case 3:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 4:
        if (elapsed() >= 500 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(3);
        }
        break;
    case 5:
        if (elapsed() >= 300 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(4);
                break;
            case 1:
                sides[1].source->f_50e740(5);
                break;
            case 2:
                sides[1].source->f_50e740(6);
                break;
            case 3:
                sides[1].source->f_50e740(8);
                break;
            }
        }
        break;
    }
}

struct Stage5Story : StoryState {
    __declspec(dllexport) void f_4f7b90();
};
void Stage5Story::f_4f7b90() {
    switch (current_phase()) {
    case 0:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(1);
        }
        break;
    case 2:
        if (elapsed() >= 150 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(2);
            sides[1].source->f_50e820();
        }
        break;
    case 3:
        if (elapsed() >= 300 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 4:
        if (elapsed() >= 300) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(4);
        }
        break;
    case 5:
        if (elapsed() >= 300 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 6:
        if (elapsed() >= 100 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(5);
                break;
            case 1:
                sides[1].source->f_50e740(6);
                break;
            case 2:
                sides[1].source->f_50e740(7);
                break;
            case 3:
                sides[1].source->f_50e740(8);
                break;
            }
        }
        break;
    }
}

struct Stage6Story : StoryState {
    __declspec(dllexport) void f_4f77a0();
};
void Stage6Story::f_4f77a0() {
    switch (current_phase()) {
    case 0:
        if (elapsed() >= 300) {
            clock = 0;
            (*this)++;
            sides[1].source->f_50e820();
        }
        break;
    case 1:
        if (elapsed() >= 200) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(0);
        }
        break;
    case 2:
        if (elapsed() >= 200) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(2);
        }
        break;
    case 3:
        if (elapsed() >= 200 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(2);
            sides[1].source->f_50e820();
        }
        break;
    case 4:
        if (elapsed() >= 200 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 5:
        if (elapsed() >= 400) {
            (*this)++;
            clock = 0;
            sides[1].info->add_extra(1);
            sides[1].source->f_50e820();
        }
        break;
    case 6:
        if (elapsed() >= 200) {
            (*this)++;
            clock = 0;
            sides[1].source->f_50e6e0(3);
        }
        break;
    case 7:
        if (elapsed() >= 300 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e6e0(10);
                break;
            case 1:
                sides[1].source->f_50e6e0(11);
                break;
            case 2:
                sides[1].source->f_50e6e0(12);
                break;
            case 3:
                sides[1].source->f_50e6e0(13);
                break;
            }
        }
        break;
    case 8:
        if (elapsed() >= 100 && !sides[1].source->receiver->busy()) {
            (*this)++;
            clock = 0;
            switch (score.difficulty()) {
            case 0:
                sides[1].source->f_50e740(14);
                break;
            case 1:
                sides[1].source->f_50e740(15);
                break;
            case 2:
                sides[1].source->f_50e740(16);
                break;
            case 3:
                sides[1].source->f_50e740(17);
                break;
            }
        }
        break;
    }
}
