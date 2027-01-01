// The recovered derived type is declared without supplying an unstudied constructor
// or destructor. These ordinary methods require the actual receiver fields only.
class TaskInf {
public:
    virtual ~TaskInf();
    virtual void disable();
    virtual void enable();
    unsigned owner_flags;
    Task *update,*draw;
};
class TitleInf : public TaskInf {
public:
    unsigned before_mode[2];
    int mode, previous_mode, phase;
    unsigned char before_clock[0x614-0x24];
    Clock time;
    unsigned menu_handle;
    unsigned char remaining[0x61ec-0x62c];

    ~TitleInf() override;
    void disable() override;
    virtual unsigned object_size() const;
    __declspec(dllexport) void f_4316b0(int next_mode);
};
static_assert(sizeof(TaskInf)==0x10 && sizeof(TitleInf)==0x61ec &&
    __builtin_offsetof(TitleInf,mode)==0x18 && __builtin_offsetof(TitleInf,previous_mode)==0x1c &&
    __builtin_offsetof(TitleInf,phase)==0x20 && __builtin_offsetof(TitleInf,time)==0x614 &&
    __builtin_offsetof(TitleInf,menu_handle)==0x628);
void TitleInf::f_4316b0(int next_mode) {
    previous_mode=mode;
    mode=next_mode;
    phase=0;
    Clock &timer = time;
    timer.assign(0);
}
