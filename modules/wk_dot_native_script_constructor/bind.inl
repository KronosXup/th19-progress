int Frame::enter_section(Frame *target, int first, void *) {
    Instruction *p = instruction();
    int name_length = p->args()[0].i;
    int old = target->stack.top;
    Value *destination = reinterpret_cast<Value *>(target->stack.at(old + 16));
    if (!old) {
        target->stack.storage[0].i = 0;
        target->stack.top += 4;
        destination = reinterpret_cast<Value *>(target->stack.at(20));
    }
    struct ArgumentDescriptor {
        char source, destination;
        Byte reserved[2];
        Value value;
    };
    auto *descriptor =
        reinterpret_cast<ArgumentDescriptor *>(reinterpret_cast<Byte *>(p) + 20 + name_length + first * 4);
    for (int index = first + 1; index < p->detail[1]; ++index, ++descriptor, ++destination) {
        Value raw = descriptor->value;
        Value out;
        if (descriptor->source == 'f' || descriptor->source == 'g') {
            float value = raw.f;
            if (p->resolves(index)) {
                if (value >= 0.f)
                    value = stack.local(int(value))->f;
                else if (value >= -100.f && value <= -1.f) {
                    Value operand;
                    stack.consume(&operand, 'f');
                    value = operand.f;
                } else
                    value = owner->resolve_float(int(value));
            }
            if (descriptor->destination == 'f')
                out.f = value;
            else
                out.i = int(value);
        } else {
            int value = f_568540(index, raw.i);
            if (descriptor->destination == 'f')
                out.f = float(value);
            else
                out.i = value;
        }
        *destination = out;
    }
    int saved = target->stack.top;
    if (old) {
        target->stack.top -= 4;
        Value v = target->stack.storage[target->stack.top / 4];
        target->stack.top = old;
        *reinterpret_cast<Value *>(target->stack.at(old - 4)) = v;
    } else
        target->stack.top = 4;
    target->stack.storage[target->stack.top / 4].i = saved;
    target->stack.top += 4;
    if (old) {
        target->stack.storage[target->stack.top / 4].f = time;
        target->stack.top += 4;
        target->stack.storage[target->stack.top / 4].i = position;
        target->stack.top += 4;
        target->stack.storage[target->stack.top / 4].i = section;
    } else {
        target->stack.storage[target->stack.top / 4].i = -1;
        target->stack.top += 4;
        target->stack.storage[target->stack.top / 4].i = -1;
        target->stack.top += 4;
        target->stack.storage[target->stack.top / 4].i = -1;
    }
    target->stack.top += 4;
    const char *name = reinterpret_cast<const char *>(p) + 20;
    Frame *previous = owner->active;
    owner->active = target;
    Context *context = owner;
    context->f_436a40(name);
    context->active->position = 0;
    context->active->time = 0;
    if (context->active->instruction()) {
        owner->active = previous;
        return 0;
    }
    report_missing(u8" error : \u672a\u5b9a\u7fa9\u306e\u95a2\u6570\u540d %s\n", name);
    position = -1;
    section = -1;
    return -1;
}
