
int Anm::support_4c8700(DrawItem *p) { prepareA(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Anm::support_4c8740(DrawItem *p) { prepareA(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Anm::support_4c8cb0(DrawItem *p) { support_4c8d30(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 0); }
int Anm::support_4c8cf0(DrawItem *p) { support_4c8d30(p, &quad_vertices[0], &quad_vertices[1], &quad_vertices[2], &quad_vertices[3]); return submit(p, 1); }

int Anm::support_4c7410(DrawItem *p) {
    prepareMatrix(p);
    int result = submit(p, 0);
    quad_vertices[0].rhw = quad_vertices[1].rhw = quad_vertices[2].rhw = quad_vertices[3].rhw = 1.f;
    return result;
}
int Anm::support_4c81e0(DrawItem *p) {
    if (prepareChecked(p))
        return -1;
    return submit(p, 0);
}
int Anm::support_4c92d0(const StageVertex *quad) {
    if (reinterpret_cast<unsigned>(current+6)>=reinterpret_cast<unsigned>(&current))
        return 1;
    memcpy(current,quad,3*sizeof(StageVertex));
    memcpy(current+3,quad+1,3*sizeof(StageVertex));
    current+=6;
    ++count;
    return 0;
}
