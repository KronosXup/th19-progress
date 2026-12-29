#include "notices.h"
void Notice::enqueue(int id, int parameter) {
    int lifetime = notice_descriptors[id].lifetime;
    int index = 0;
    for (auto &row : requests) {
        if (row.id < 0)
            break;
        if (row.id == id) {
            if (row.count <= 59) {
                row.values[row.count] = parameter;
                ++row.count;
            }
            return;
        }
        ++index;
    }
    if (index >= 12)
        return;
    if (unsigned(index) >= 12)
        reject_index();
    Request &current = requests[index];
    current.id = id;
    current.values[0] = parameter;
    current.count = 1;
    channels[id].lifetime = lifetime;
}
