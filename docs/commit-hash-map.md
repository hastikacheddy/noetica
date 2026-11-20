# Commit hash map

On 2026-11-20, before the repository was made public, the history of `main`
was rewritten to replace the author and committer email with a GitHub noreply
address. The rewrite changed **metadata only**: every rewritten commit has a
byte-identical tree (the same code, configs and results) and the same message
as its original. This was verified commit by commit.

Run records, result files, commit messages and docs written before the
rewrite cite the original hashes. Use this table to find the equivalent
commit. Verify any row yourself with `git rev-parse <new>^{tree}`; the tree
hash is unchanged by the rewrite.

An earlier rewrite on the same day (messages only, trees identical) had
already replaced two unpushed commits: `62e1903` → `0c1bd52` and
`8aabebb` → `e622188`. Those intermediate hashes appear in the table's
"original" column, and `62e1903` and `8aabebb` are mentioned in some commit
messages and docs.

| Original | Current | Subject |
| --- | --- | --- |
| `0b120a5` | `20167bd` | Initialize NOETICA research repository (Phase 1) |
| `d93bfc2` | `56dd3ea` | Point repository URLs at hastikacheddy/noetica |
| `798a733` | `3f8175a` | Phase 2: audit Keller 2016 and add EXP-OLF-001 baseline pipeline |
| `2464571` | `ef23804` | EXP-OLF-001 results from clean commit 798a733 |
| `138420b` | `675ef6d` | Declare EXP-OLF-001b (widened ridge alpha grid) before running |
| `7b13d75` | `07cba55` | EXP-OLF-001b results: alpha optimum is interior; 001 result stands |
| `d0e6f97` | `e506b2f` | Declare EXP-OLF-001c (per-target ridge alpha) before running |
| `bd0228f` | `26b1920` | EXP-OLF-001c results: per-target alpha gives no detectable gain |
| `753d6bb` | `e876e95` | Declare EXP-OLF-002 (RDKit descriptors input) before running |
| `c959185` | `69e104c` | EXP-OLF-002 results: descriptors match fingerprints overall |
| `a7a3ba6` | `0d32c24` | Declare EXP-OLF-003 (combined fingerprints + descriptors) before running |
| `708e9ef` | `dafb32e` | EXP-OLF-003 results: combined input, no detectable gain over either |
| `0c1bd52` | `b1b5c30` | Declare ANA-OLF-001 (paired bootstrap of input comparisons) before running |
| `e622188` | `2d5ddc4` | Fix ANA-OLF-001 console output on Windows (cp1252 cannot encode delta) |
| `394a39d` | `f653944` | ANA-OLF-001 results: combined input beats fingerprints in paired test |
| `cbdf5b8` | `d1235c5` | Add results figures to README |
