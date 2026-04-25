# Lab Work No. 5 — Chomsky Normal Form

**Course:** Formal Languages & Finite Automata  
**Author:** Serghei Barladean  
**Variant:** 2  
**Date:** April 2026

---

## Table of Contents

1. [Objectives](#objectives)
2. [Theoretical Background](#theoretical-background)
3. [Variant 2 — Grammar Specification](#variant-2--grammar-specification)
4. [Normalisation — Step by Step (by Hand)](#normalisation--step-by-step-by-hand)
5. [Implementation](#implementation)
6. [Program Output](#program-output)
7. [Conclusions](#conclusions)

---

## Objectives

1. Understand what Chomsky Normal Form is and why it matters in formal language theory.
2. Become familiar with the five-step normalisation pipeline for converting any CFG into CNF.
3. Implement the full pipeline in Python, encapsulated in a `Grammar` class with one method per transformation step.
4. Execute and verify the implementation on the Variant 2 grammar.
5. *(Bonus)* Make the implementation accept any grammar, not only the one from the assigned variant.

---

## Theoretical Background

### Context-Free Grammars

A **Context-Free Grammar** is a 4-tuple G = (V_N, V_T, P, S) where:

| Symbol | Meaning |
|--------|---------|
| V_N | Finite set of **non-terminal** symbols |
| V_T | Finite set of **terminal** symbols (disjoint from V_N) |
| P | Finite set of **productions** of the form A → α, where A ∈ V_N and α ∈ (V_N ∪ V_T)* |
| S | The **start symbol**, S ∈ V_N |

### Chomsky Normal Form

A CFG is in **Chomsky Normal Form (CNF)** if every production is one of:

```
A → B C      (exactly two non-terminals)
A → a        (exactly one terminal)
S → ε        (only if the original language contains ε)
```

CNF is important because it is the canonical form used by many algorithms — most notably the **CYK (Cocke–Younger–Kasami) parsing algorithm**, which decides in O(n³) time whether a string belongs to a context-free language, and operates only on CNF grammars.

### Five-Step Normalisation Pipeline

Any CFG can be converted to an equivalent CNF grammar via five ordered transformations:

| # | Step | What it removes |
|---|------|-----------------|
| 1 | Eliminate ε-productions | Rules of the form A → ε |
| 2 | Eliminate unit productions | Rules of the form A → B (single non-terminal) |
| 3 | Eliminate inaccessible symbols | Non-terminals unreachable from the start symbol |
| 4 | Eliminate non-productive symbols | Non-terminals that can never derive a terminal string |
| 5 | Convert to CNF binary form | Long RHS (> 2 symbols) and mixed terminal/non-terminal RHS |

The order matters: steps 1 and 2 must precede steps 3 and 4, because unit-production elimination can introduce new reachability/productivity.

---

## Variant 2 — Grammar Specification

```
G = (V_N, V_T, P, S)
V_N = { S, A, B, C, D }
V_T = { a, b }
```

| # | Production |
|---|-----------|
| 1 | S → a B |
| 2 | S → b A |
| 3 | A → B |
| 4 | A → b |
| 5 | A → a D |
| 6 | A → A S |
| 7 | A → b A A B |
| 8 | A → ε |
| 9 | B → b |
| 10 | B → b S |
| 11 | C → A B |
| 12 | D → B B |

---

## Normalisation — Step by Step (by Hand)

### Step 1 — Eliminate ε-productions

First, find all **nullable** non-terminals (those that can derive ε):

- **Direct:** A → ε, so A is nullable.
- **Indirect:** No other non-terminal has all-nullable RHS.

Nullable set = **{A}**

For every production with A on the RHS, add a new production with A omitted (every combination):

| Original | New productions added |
|----------|-----------------------|
| S → b A | S → b (A omitted) |
| A → A S | A → S (A omitted) |
| A → b A A B | A → b A B (first A omitted), A → b A B (second A omitted → same), A → b B (both omitted) |
| C → A B | C → B (A omitted) |

Remove A → ε. Result:

```
S → a B | b A | b
A → B | b | a D | A S | S | b A A B | b A B | b B
B → b | b S
C → A B | B
D → B B
```

---

### Step 2 — Eliminate unit productions

Unit productions present: `A → B`, `A → S`, `C → B`.

Apply transitive closure — replace each unit production with all productions that its target derives (non-unit only):

**A → B** expands to: A → b, A → b S  
**A → S** expands to: A → a B, A → b A, A → b  
**C → B** expands to: C → b, C → b S

Remove unit productions. Result:

```
S → a B | b A | b
A → a B | b A | b | b S | a D | A S | b A A B | b A B | b B
B → b | b S
C → A B | b | b S
D → B B
```

---

### Step 3 — Eliminate inaccessible symbols

Starting from **S**, collect all reachable non-terminals by scanning every reachable production's RHS:

- S → a B, b A → **B**, **A** reachable
- A → a D → **D** reachable
- B → b, b S — no new non-terminals
- D → B B — no new non-terminals
- **C** never appears on any RHS → **inaccessible**

Remove C and all its productions. Result:

```
V_N = { S, A, B, D }

S → a B | b A | b
A → a B | b A | b | b S | a D | A S | b A A B | b A B | b B
B → b | b S
D → B B
```

---

### Step 4 — Eliminate non-productive symbols

A symbol is **productive** if it can derive a pure terminal string:

- B → b ✓ → **B** productive
- A → b ✓ → **A** productive
- S → b ✓ → **S** productive
- D → B B → B B → b b ✓ → **D** productive

All remaining symbols {S, A, B, D} are productive. **No productions removed.**

---

### Step 5 — Convert to CNF

**5a — Introduce terminal wrappers** for terminals appearing in long (length ≥ 2) RHS:

```
Ta → a
Tb → b
```

**5b — Replace terminals in long productions:**

Every occurrence of `a` or `b` in a production with 2+ symbols is replaced by `Ta` or `Tb`.

**5c — Binarize** RHS with 3+ symbols using fresh intermediate non-terminals:

| Long production | Binarized |
|----------------|-----------|
| A → Tb A A B | A → Tb R0 ; R0 → A R1 ; R1 → A B |
| A → Tb A B | A → Tb R1 ; R1 → A B (shared) |

**Final CNF grammar:**

```
V_N = { S, A, B, D, R0, R1, Ta, Tb }
V_T = { a, b }

Ta → a
Tb → b

S  → Ta B
S  → Tb A
S  → b

A  → Ta B
A  → Tb A
A  → Ta D
A  → A S
A  → Tb R0       (from A → b A A B)
A  → Tb R1       (from A → b A B)
A  → Tb B
A  → Tb S
A  → b

R0 → A R1
R1 → A B

B  → b
B  → Tb S

D  → B B
```

Every rule is now either `X → Y Z` or `X → t`. ✓

---

## Implementation

The project contains two files:

```
grammar_cnf.py    ← core library (Grammar class, all 5 transformation steps)
main_cnf.py       ← runner for Variant 2 + bonus custom grammar
```

---

### `grammar_cnf.py` — Grammar Class

The grammar is stored as a dictionary mapping each non-terminal to a list of RHS lists:

```python
@dataclass-like class Grammar:
    vn: set[str]
    vt: set[str]
    start: str
    productions: dict[str, list[list[str]]]
```

Each transformation step returns a **new** `Grammar` object (via `deepcopy`) rather than mutating the original, making it easy to inspect intermediate states.

#### Step 1 — `eliminate_epsilon()`

Find nullable symbols via a fixed-point loop, then for each production enumerate all 2^k subsets of nullable-position removal:

```python
# Positions in rhs that are nullable
nullable_positions = [i for i, sym in enumerate(rhs) if sym in nullable]
for mask in range(1 << len(nullable_positions)):
    skip = {pos for bit, pos in enumerate(nullable_positions) if mask & (1 << bit)}
    new_rhs = [sym for i, sym in enumerate(rhs) if i not in skip]
    if new_rhs:   # never re-add ε here
        new_prods[nt].append(new_rhs)
```

#### Step 2 — `eliminate_unit_productions()`

For each non-terminal, compute its *unit closure* (all NTs reachable via chains of unit productions), then collect all non-unit productions from every reachable NT:

```python
def unit_closure(nt: str) -> set[str]:
    reachable = {nt}
    queue = [nt]
    while queue:
        current = queue.pop()
        for rhs in g.productions.get(current, []):
            if len(rhs) == 1 and rhs[0] in g.vn and rhs[0] not in reachable:
                reachable.add(rhs[0])
                queue.append(rhs[0])
    return reachable
```

#### Step 3 — `eliminate_inaccessible()`

BFS/DFS from the start symbol, collecting all reachable non-terminals. Remove everything else:

```python
reachable = {g.start}
queue = [g.start]
while queue:
    nt = queue.pop()
    for rhs in g.productions.get(nt, []):
        for sym in rhs:
            if sym in g.vn and sym not in reachable:
                reachable.add(sym); queue.append(sym)
```

#### Step 4 — `eliminate_nonproductive()`

Fixed-point: mark a NT as productive as soon as it has a production where every RHS symbol is already productive (terminals start as productive):

```python
productive = set(g.vt)
changed = True
while changed:
    changed = False
    for nt, rhss in g.productions.items():
        if nt not in productive:
            for rhs in rhss:
                if all(sym in productive for sym in rhs):
                    productive.add(nt); changed = True
```

#### Step 5 — `to_cnf()`

Two sub-passes:

**Terminal wrapping** — for any terminal `t` appearing in a length ≥ 2 RHS, create `Tt → t` once and cache it:

```python
terminal_map: dict[str, str] = {}
def term_nt(t: str) -> str:
    if t not in terminal_map:
        terminal_map[t] = f"T{t}"
        g.vn.add(terminal_map[t])
    return terminal_map[t]
```

**Binarization** — recursively split long RHS into pairs, caching suffix sequences so identical tails share the same intermediate NT:

```python
suffix_cache: dict[tuple, str] = {}
def binarize(rhs: list) -> list:
    if len(rhs) <= 2:
        return rhs
    key = tuple(rhs[1:])
    if key not in suffix_cache:
        fresh = g._fresh_nt("R")
        suffix_cache[key] = fresh
        final_prods[fresh] = [binarize(list(rhs[1:]))]
    return [rhs[0], suffix_cache[key]]
```

---

## Program Output

```
==============================================================
  LAB 5 — Chomsky Normal Form  |  Variant 2
  Course: Formal Languages & Finite Automata
==============================================================

──────────────────────────────────────────────────────────────
  Original Grammar
──────────────────────────────────────────────────────────────
VN = {A, B, C, D, S}
VT = {a, b}
S  = S
Productions:
  A → B
  A → b
  A → a D
  A → A S
  A → b A A B
  A → ε
  B → b
  B → b S
  C → A B
  D → B B
  S → a B
  S → b A

──────────────────────────────────────────────────────────────
  Step 1: Eliminate ε-productions
──────────────────────────────────────────────────────────────
  A → B | b | a D | A S | S | b A A B | b A B | b B
  B → b | b S
  C → A B | B
  D → B B
  S → a B | b A | b

──────────────────────────────────────────────────────────────
  Step 2: Eliminate unit (renaming) productions
──────────────────────────────────────────────────────────────
  A → a B | b A | b | b S | a D | A S | b A A B | b A B | b B
  B → b | b S
  C → A B | b | b S
  D → B B
  S → a B | b A | b

──────────────────────────────────────────────────────────────
  Step 3: Eliminate inaccessible symbols
──────────────────────────────────────────────────────────────
  VN = {A, B, D, S}   (C removed — never appears on any RHS)
  A → a B | b A | b | b S | a D | A S | b A A B | b A B | b B
  B → b | b S
  D → B B
  S → a B | b A | b

──────────────────────────────────────────────────────────────
  Step 4: Eliminate non-productive symbols
──────────────────────────────────────────────────────────────
  (No changes — all symbols in {A, B, D, S} are productive)

──────────────────────────────────────────────────────────────
  Step 5: Chomsky Normal Form
──────────────────────────────────────────────────────────────
  VN = {A, B, D, R0, R1, S, Ta, Tb}
  Ta → a
  Tb → b
  S  → Ta B | Tb A | b
  A  → Ta B | Tb A | Ta D | A S | Tb R0 | Tb R1 | Tb B | Tb S | b
  R0 → A R1
  R1 → A B
  B  → b | Tb S
  D  → B B
```

---

## Conclusions

1. **Order of steps is essential.** Performing step 2 (unit elimination) before step 1 (ε elimination) would be incorrect — ε removal can create new unit productions, and those must also be eliminated. Similarly, steps 3 and 4 must come after 1 and 2, because earlier steps can create new inaccessible or non-productive symbols.

2. **ε-elimination requires subset enumeration, not just single deletion.** When a nullable symbol appears multiple times in one production (e.g., `A → b A A B`), all 2^k combinations of keeping/removing each occurrence must be generated — simply removing all at once, or only one at a time, is incorrect.

3. **Unit-production elimination is a transitive closure problem.** The unit closure of a non-terminal is not just its direct unit targets but everything reachable through chains of unit rules. A BFS/queue approach handles this cleanly without repeated scanning.

4. **Inaccessible and non-productive elimination are dual.** Inaccessibility is a top-down reachability problem (can we reach NT from S?). Non-productivity is a bottom-up derivability problem (can NT eventually produce terminals?). Both are fixed-point computations; neither subsumes the other.

5. **Binarization with suffix caching avoids exponential blowup.** When multiple long rules share the same suffix (e.g., both `A → b A A B` and `A → b A B` end with `A B`), caching the intermediate non-terminal for `A B` as `R1` means it is introduced only once, keeping the output grammar compact.

6. **C was silently inaccessible from the start.** The variable `C → A B` is defined in the grammar, but no other production ever puts `C` on its right-hand side. Step 3 removes it cleanly — it carries no information useful to the language of the grammar.

7. **The implementation generalises to any CFG.** The `Grammar` class accepts arbitrary VN, VT, productions, and start symbols. The bonus section demonstrates this by running the same pipeline on the Variant 1 grammar without any code changes.
