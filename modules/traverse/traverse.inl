struct Projectile;
struct ProjectileManager {
    u8 prefix[0x8156d4];
    List<Projectile> nodes;
    __declspec(dllexport) void f_40e070() { nodes.finish(); }
    __declspec(dllexport) Projectile *f_40e0a0() {
        auto *p = nodes.next();
        return p ? p->item : nullptr;
    }
    __declspec(dllexport) Projectile *f_40e0d0() {
        auto *p = nodes.first();
        return p ? p->item : nullptr;
    }
};
void EnemyManager::f_40ea60() { nodes.finish(); }
Enemy *EnemyManager::f_40eab0() {
    auto *p = nodes.first();
    return p ? p->item : nullptr;
}
struct Subtask {
    u8 prefix[8];
    Node<Subtask> node;
};
struct SubtaskStore {
    u8 prefix[0x38];
    unsigned count;
    __declspec(dllexport) void f_40eb10(Subtask *v) {
        v->node.unlink();
        --count;
    }
};
static_assert(__builtin_offsetof(ProjectileManager, nodes) == 0x8156d4 &&
              __builtin_offsetof(EnemyManager, nodes) == 0x4b4c);
