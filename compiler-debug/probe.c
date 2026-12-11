int sum(const int *p, unsigned n) {
    int s = 0;
    while (n--) s += *p++;
    return s;
}
int select_value(int a, int b) { return a > b ? a : b; }
unsigned scale(unsigned a) { return a * 7u; }
