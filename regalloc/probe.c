extern int combine(int, int, int, int);
int probe(int a, int b, int c, int d) {
    int x = a + b, y = c + d;
    int t = combine(x, y, a, d);
    return t + x - y;
}
