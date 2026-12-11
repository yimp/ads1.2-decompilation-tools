extern int source(int);
int spill_probe(int a) {
    int x0 = source(a), x1 = source(a + 1);
    int x2 = source(a + 2), x3 = source(a + 3);
    int x4 = source(a + 4), x5 = source(a + 5);
    return x0 + x1 + x2 + x3 + x4 + x5;
}
