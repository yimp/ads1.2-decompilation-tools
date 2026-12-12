# Observed block fixture

`block.txt` is the final pre-graph L5 block from a previously captured standard diagnostic run; `clashes.txt` is its separately observed whole-function clash listing. No original application code, private symbols, full logs or commercial binaries. The probe was independently written, with normal prototypes:

```c
extern int state[2];
extern int word_a, word_b;
extern signed char *source(void);
extern void sink(unsigned, const char *, int, int, int);
extern const char fmt[];
void probe(void) {
    signed char *obj=source();
    if(word_a!=word_b) {
        int last=state[1];
        signed char *p=obj+32;
        sink(0x150004u, fmt, p[8]+1, word_a, last);
    }
}
```

Build 805, flags `-O2 -Otime -zo -apcs /rwpi/interwork/ropi -cpu ARM7EJ-S -fa -zc -c -zqgrkv@probe`. The observed successor set of L5 is r9 r13. Local predicted vs observed virtual edges: 19/19. The diagnostic capture is from earlier research, not a new compilation in this release. Line numbers and virtual IDs may vary with source formatting/build. This same probe also illustrates why final machine code must be checked after allocation (see [backend notes](../../compiler-debug/backend-notes.md)).
