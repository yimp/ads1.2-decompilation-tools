# Observed ICODE spellings

Working reference from Build 805 Thumb integer traces, not an official or complete IR specification. `d`, `a`, `b` are register IDs, `k` is an immediate, `V` a variable binder. A dash is an unused field. The model deliberately ignores type/width flags beyond the explicit observed aliases below.

| Spelling | Working interpretation | Def | Use |
| --- | --- | --- | --- |
| MOVK d,-,k | constant | d | none |
| MOVR d,-,a | copy | d | a |
| ADCON d,-,symbol | address constant | d | none |
| ADCON d,a,symbol | observed CSE slave address | d | a |
| LDRVa4 d,-,V [rN] | read word from register binder | d | N |
| STRVa4 a,-,V [rN] | write register binder | N | a |
| LDRVa4 d,-,V | non-register variable read (model assumes stack) | d | r13 |
| STRVa4 a,-,V | non-register variable write | none | a (effect retained) |
| LDRKa4 d,a,k | word load with immediate offset | d | a |
| LDRRa4 d,a,b | word load with register offset | d | a,b |
| LDRBKs d,a,k | signed byte load with immediate offset | d | a |
| ADDK d,a,k | addition with immediate | d | a |
| SHLK d,a,k | left shift immediate | d | a |
| EXTEND d,a,k | observed extension operation | d | a |
| CALLK 0,descriptor,'f' | direct integer call | r0-r3,r12,r14 | listed integer register arguments |
| NOOP / SETSPENV | no-op / stack-environment bookkeeping | ignored | ignored |
| B -,-,L or RETLAB | unconditional transfer | ignored | successor supplied |

The parser accepts ADCONb4 and LDRKa4b4 as aliases for this analysis only. CALLK examples: `0, 0(0,0=>1)(), 'source'` and `0, 5(4,0=>0)(3:0, 3:1, 3:2, 3:3), 'sink'`. Stack argument stores occur separately. These descriptor fields are not a fully decoded call signature. The copy model suppresses interference for equal value identities, not all registers connected by a historical copy. CMPR, CMPK, conditional B and LDRBRs also appear in traces, but are outside this parser's supported forms. LDRBRs is observed in late emission as a signed byte load using two registers. Do not infer semantics of unknown suffixes from spelling alone.
