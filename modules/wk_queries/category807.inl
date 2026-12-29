namespace error807 {
struct Category;
struct Condition {
    int value;
    const Category *category;
    Condition()=default;
    Condition(int v, const Category &c):value(v),category(&c) {}
};
struct Category {
    virtual void teardown()=0;
    virtual void describe()=0;
    virtual void message()=0;
    virtual Condition* default_condition(Condition* out,int n) const=0;
    unsigned id;
    __declspec(dllexport) bool f_406300(const Condition &code,int condition) const {
        return id==code.category->id && code.value==condition;
    }
    __declspec(dllexport) Condition f_406330(int n) const { return Condition(n,*this); }
    __declspec(dllexport) bool f_406350(int value,const Condition &condition) const {
        Condition storage;
        const Condition* implied=default_condition(&storage,value);
        return implied->category->id==condition.category->id && implied->value==condition.value;
    }
};
static_assert(sizeof(Condition)==8 && __builtin_offsetof(Condition,category)==4);
static_assert(__builtin_offsetof(Category,id)==4);
}
