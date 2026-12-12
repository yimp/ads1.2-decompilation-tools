# Binder identity, CSE and matching

Observations from controlled Build 805 Thumb source variants, not universal source-rewrite rules.

- A source local may appear as `STRVa4`/`LDRVa4` with a named register binder. A compiler-created `<Anon...>` binder can instead hold a common expression. Removing an explicit local may therefore alter the copy chain and graph even when the final code performs the same reads.
- In a tested branch with an ordinary nonvolatile word, repeated references across two comparisons and their terminal call arguments were optimized into one read. The anonymous binder used a different physical register from the explicit local. No intervening call or store was introduced. Do not assume repeated loads can always be cached, especially with volatile or aliased memory.
- In one controlled declaration-order pair, the same live ICODE operation sequence, 79 role-aligned local edges and equal weights/dynamic degrees for two pointers accompanied swapped virtual IDs and physical registers. This supports tie/order sensitivity but does not isolate all preferences or prove a universal ID rule.
- Exchanging operands of an integer address addition changed graph structure and preferences even with equal observed weights/tie/binder order. A graph/preference hybrid model isolated the graph change as sufficient for the desired primary assignments in that specific pair. Hybrid graphs need not be realizable from C.
- Global address CSE and copy preferences can connect distant branches. A local source edit can alter registers in otherwise untouched code; even a spilled shared node may have related copy partners. Inspect the complete image after each local edit.

Practical workflow: identify the intended register roles, inspect the last pre-graph ICODE, compare binders by value role (not numeric ID alone), inspect dynamic degree and preference changes, then recompile with the original compiler. The model cannot infer the original C structure uniquely. Keep machine-code and semantic checks separate.
