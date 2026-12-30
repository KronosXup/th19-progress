namespace tagged807 {
Value *Value::f_438e40(const Value *source) {
    auto *sizes = source->extra_counts ? source->extra_counts : &source->inline_count;
    auto kind = source->tag;
    unsigned char letter = kind == 'c' ? source->subtag : 0;
    const void *address = source->data;
    if (!address && kind != '*' && !source->rank)
        address = source->inline_value;
    auto dimensions = source->rank;
    release_storage(nullptr, 0);
    initialize(address, kind, letter, dimensions, sizes, 1);
    return this;
}
template <unsigned char Tag> inline Value *Value::assign_if(const Value *source) {
    if (source->kind() == Tag)
        f_438e40(source);
    return this;
}
Value *Value::assign_integer(const Value *source) { return assign_if<'i'>(source); }
Value *Value::f_435a90(const Value *source) { return assign_if<'D'>(source); }
Value *Value::f_43da90(const Value *source) { return assign_if<'b'>(source); }
Value *Value::f_447d70(const Value *source) { return assign_if<'s'>(source); }
Value *Value::f_448300(const Value *source) { return assign_if<'o'>(source); }
Value *Value::f_448330(const Value *source) { return assign_if<'h'>(source); }
} // namespace tagged807
