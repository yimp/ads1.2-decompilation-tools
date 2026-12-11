extern int f(int);
extern unsigned word;
int probe(unsigned x)
{
    switch (x) {
    case 0: return f(3);
    case 1: return f(17);
    case 2: return f(2);
    case 3: return f(41);
    case 4: return f(9);
    case 5: return f(22);
    case 6: return f(37);
    case 7: return f(4);
    case 8: return f(100);
    case 9: return f(6);
    default: return (int)word + 0x12345678;
    }
}
