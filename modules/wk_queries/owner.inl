class CreationLock {
    Lock &guard;

  public:
    __forceinline explicit CreationLock(Lock &m) : guard(m) {
        if (enter(&guard))
            raise_error(5);
        if (guard.depth == 0x7fffffff) {
            --guard.depth;
            raise_error(6);
        }
    }
    __forceinline ~CreationLock() noexcept { leave(&guard); }
    CreationLock(const CreationLock &) = delete;
    CreationLock &operator=(const CreationLock &) = delete;
};
