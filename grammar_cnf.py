"""
Lab 5 — Chomsky Normal Form | Variant 2
Course: Formal Languages & Finite Automata
Author: Serghei Barladean

Converts any Context-Free Grammar to Chomsky Normal Form through five
ordered transformations:
  1. Eliminate ε-productions
  2. Eliminate unit (renaming) productions
  3. Eliminate inaccessible symbols
  4. Eliminate non-productive symbols
  5. Convert remaining rules to CNF binary form
"""

from __future__ import annotations
from copy import deepcopy
from typing import Dict, List, Set, Tuple


# ── helpers ────────────────────────────────────────────────────────────────────
def _powerset_nonempty(items: list) -> list[list]:
    """Return all non-empty subsets of *items* (used for ε-elimination)."""
    result = []
    n = len(items)
    for mask in range(1, 1 << n):
        subset = [items[i] for i in range(n) if mask & (1 << i)]
        result.append(subset)
    return result


# ── main class ─────────────────────────────────────────────────────────────────
class Grammar:
    """
    Represents a Context-Free Grammar and provides step-by-step CNF conversion.

    Attributes:
        vn (set[str])               Non-terminal symbols
        vt (set[str])               Terminal symbols
        start (str)                 Start symbol
        productions (dict)          {non-terminal: [list of RHS strings]}
                                    Each RHS is a list of symbol strings.
    """

    def __init__(
        self,
        vn: Set[str],
        vt: Set[str],
        productions: Dict[str, List[List[str]]],
        start: str,
    ):
        self.vn = set(vn)
        self.vt = set(vt)
        self.start = start
        # Deep-copy so callers can't mutate our internal state
        self.productions: Dict[str, List[List[str]]] = {
            nt: [list(rhs) for rhs in rhss]
            for nt, rhss in productions.items()
        }
        # Counter for generating fresh non-terminal names
        self._fresh_counter = 0

    # ── display ───────────────────────────────────────────────────────────────
    def __str__(self) -> str:
        lines = [
            f"VN = {{{', '.join(sorted(self.vn))}}}",
            f"VT = {{{', '.join(sorted(self.vt))}}}",
            f"S  = {self.start}",
            "Productions:",
        ]
        for nt in sorted(self.productions):
            for rhs in self.productions[nt]:
                rhs_str = " ".join(rhs) if rhs else "ε"
                lines.append(f"  {nt} → {rhs_str}")
        return "\n".join(lines)

    # ── fresh name generator ──────────────────────────────────────────────────
    def _fresh_nt(self, prefix: str = "X") -> str:
        """Return a fresh non-terminal name that does not clash with existing ones."""
        while True:
            name = f"{prefix}{self._fresh_counter}"
            self._fresh_counter += 1
            if name not in self.vn and name not in self.vt:
                return name

    # ── Step 1: Eliminate ε-productions ──────────────────────────────────────
    def eliminate_epsilon(self) -> "Grammar":
        """
        Remove all productions of the form A → ε.
        For each production containing a nullable symbol on the RHS, add
        a new production with that symbol omitted (in every combination).
        If the start symbol is nullable, add S → ε back at the end.
        """
        g = deepcopy(self)

        # Find all nullable non-terminals (those that can derive ε)
        nullable: Set[str] = set()
        # Direct nullable: NT → ε
        for nt, rhss in g.productions.items():
            if [] in rhss or ["ε"] in rhss:
                nullable.add(nt)
        # Indirect nullable: NT → A B C where all symbols are nullable
        changed = True
        while changed:
            changed = False
            for nt, rhss in g.productions.items():
                if nt not in nullable:
                    for rhs in rhss:
                        if rhs and all(sym in nullable for sym in rhs):
                            nullable.add(nt)
                            changed = True

        start_was_nullable = g.start in nullable

        # For every production, generate all versions with nullables removed
        new_prods: Dict[str, List[List[str]]] = {nt: [] for nt in g.vn}
        for nt, rhss in g.productions.items():
            for rhs in rhss:
                if rhs == [] or rhs == ["ε"]:
                    continue  # drop ε directly; may add back for start later
                # Positions in rhs that are nullable
                nullable_positions = [i for i, sym in enumerate(rhs) if sym in nullable]
                seen: Set[tuple] = set()
                for subset in _powerset_nonempty(list(range(len(rhs)))):
                    # Build RHS keeping all positions NOT in this subset of nullable ones
                    # "subset" here = positions to *keep*
                    pass
                # Simpler: generate all 2^k combos of (include / exclude) nullable positions
                for mask in range(1 << len(nullable_positions)):
                    new_rhs = []
                    skip = set()
                    for bit, pos in enumerate(nullable_positions):
                        if mask & (1 << bit):
                            skip.add(pos)
                    new_rhs = [sym for i, sym in enumerate(rhs) if i not in skip]
                    if new_rhs:  # never add empty (ε) back here
                        key = tuple(new_rhs)
                        if key not in seen:
                            seen.add(key)
                            new_prods[nt].append(list(new_rhs))

        # If start was nullable, re-add S → ε
        if start_was_nullable:
            new_prods[g.start].append([])

        g.productions = new_prods
        return g

    # ── Step 2: Eliminate unit productions ───────────────────────────────────
    def eliminate_unit_productions(self) -> "Grammar":
        """
        Remove productions A → B where B is a single non-terminal.
        Replace them by adding all productions that B derives, transitively.
        """
        g = deepcopy(self)

        def unit_closure(nt: str) -> Set[str]:
            """All non-terminals reachable from nt via unit productions."""
            reachable = {nt}
            queue = [nt]
            while queue:
                current = queue.pop()
                for rhs in g.productions.get(current, []):
                    if len(rhs) == 1 and rhs[0] in g.vn and rhs[0] not in reachable:
                        reachable.add(rhs[0])
                        queue.append(rhs[0])
            return reachable

        new_prods: Dict[str, List[List[str]]] = {nt: [] for nt in g.vn}
        for nt in g.vn:
            seen: Set[tuple] = set()
            for reachable_nt in unit_closure(nt):
                for rhs in g.productions.get(reachable_nt, []):
                    # Keep only non-unit productions
                    if not (len(rhs) == 1 and rhs[0] in g.vn):
                        key = tuple(rhs)
                        if key not in seen:
                            seen.add(key)
                            new_prods[nt].append(list(rhs))

        g.productions = new_prods
        return g

    # ── Step 3: Eliminate inaccessible symbols ────────────────────────────────
    def eliminate_inaccessible(self) -> "Grammar":
        """
        Remove all non-terminals (and their productions) that cannot be reached
        from the start symbol via any sequence of derivations.
        """
        g = deepcopy(self)

        reachable: Set[str] = {g.start}
        queue = [g.start]
        while queue:
            nt = queue.pop()
            for rhs in g.productions.get(nt, []):
                for sym in rhs:
                    if sym in g.vn and sym not in reachable:
                        reachable.add(sym)
                        queue.append(sym)

        # Remove unreachable non-terminals
        g.vn = reachable
        g.productions = {nt: rhss for nt, rhss in g.productions.items() if nt in reachable}
        return g

    # ── Step 4: Eliminate non-productive symbols ──────────────────────────────
    def eliminate_nonproductive(self) -> "Grammar":
        """
        Remove all non-terminals that can never derive a string of terminals.
        A symbol is productive if:
          - it is a terminal, OR
          - it has a production where every RHS symbol is productive.
        """
        g = deepcopy(self)

        productive: Set[str] = set(g.vt)
        changed = True
        while changed:
            changed = False
            for nt, rhss in g.productions.items():
                if nt not in productive:
                    for rhs in rhss:
                        if all(sym in productive for sym in rhs):
                            productive.add(nt)
                            changed = True

        nonproductive = g.vn - productive
        g.vn -= nonproductive
        new_prods: Dict[str, List[List[str]]] = {}
        for nt, rhss in g.productions.items():
            if nt in g.vn:
                filtered = [
                    rhs for rhs in rhss
                    if all(sym in productive for sym in rhs)
                ]
                if filtered:
                    new_prods[nt] = filtered
        g.productions = new_prods
        return g

    # ── Step 5: Convert to CNF ────────────────────────────────────────────────
    def to_cnf(self) -> "Grammar":
        """
        Convert the grammar to Chomsky Normal Form.

        Every production will be either:
          A → B C    (exactly two non-terminals)
          A → a      (exactly one terminal)
          S → ε      (only if start symbol derives ε)

        Two sub-steps:
          (a) Replace every terminal 'a' appearing in a long RHS with a
              dedicated non-terminal  T_a → a
          (b) Break every RHS with more than 2 symbols into binary rules
              using fresh intermediate non-terminals.
        """
        g = deepcopy(self)

        # (a) Terminal wrappers
        terminal_map: Dict[str, str] = {}  # 'a' → 'Ta'

        def term_nt(t: str) -> str:
            if t not in terminal_map:
                name = f"T{t}"
                # Make sure the name is fresh
                while name in g.vn or name in g.vt:
                    name = name + "_"
                terminal_map[t] = name
                g.vn.add(name)
            return terminal_map[t]

        new_prods: Dict[str, List[List[str]]] = {nt: [] for nt in g.vn}

        for nt, rhss in g.productions.items():
            for rhs in rhss:
                if len(rhs) <= 1:
                    # A → a  or  S → ε  — already CNF
                    new_prods[nt].append(list(rhs))
                else:
                    # Replace terminals in mixed/long productions
                    converted = []
                    for sym in rhs:
                        if sym in g.vt:
                            converted.append(term_nt(sym))
                        else:
                            converted.append(sym)
                    new_prods[nt].append(converted)

        # Add terminal wrapper productions
        for t, wrapper in terminal_map.items():
            if wrapper not in new_prods:
                new_prods[wrapper] = []
            new_prods[wrapper].append([t])

        g.productions = new_prods

        # (b) Binarize: break rules with 3+ symbols into chains of binary rules
        # Cache: tuple → fresh NT (so identical suffixes share the same helper)
        suffix_cache: Dict[tuple, str] = {}

        def binarize(rhs: list) -> list:
            """Return a 2-element list [X, Y] representing this RHS."""
            if len(rhs) <= 2:
                return rhs
            key = tuple(rhs[1:])
            if key not in suffix_cache:
                fresh = g._fresh_nt("R")
                g.vn.add(fresh)
                suffix_cache[key] = fresh
                # Recursively binarize the tail
                tail = binarize(list(rhs[1:]))
                if fresh not in final_prods:
                    final_prods[fresh] = []
                final_prods[fresh].append(tail)
            return [rhs[0], suffix_cache[key]]

        final_prods: Dict[str, List[List[str]]] = {}
        for nt, rhss in new_prods.items():
            final_prods[nt] = []
            for rhs in rhss:
                if len(rhs) >= 3:
                    final_prods[nt].append(binarize(rhs))
                else:
                    final_prods[nt].append(list(rhs))

        g.productions = final_prods
        return g

    # ── Full pipeline ─────────────────────────────────────────────────────────
    def to_cnf_verbose(self) -> List[Tuple[str, "Grammar"]]:
        """
        Run all five normalisation steps in order and return a list of
        (step_label, grammar_after_step) tuples so the caller can print
        the intermediate state at each stage.
        """
        steps = []
        g = self

        g1 = g.eliminate_epsilon()
        steps.append(("Step 1: Eliminate ε-productions", g1))

        g2 = g1.eliminate_unit_productions()
        steps.append(("Step 2: Eliminate unit (renaming) productions", g2))

        g3 = g2.eliminate_inaccessible()
        steps.append(("Step 3: Eliminate inaccessible symbols", g3))

        g4 = g3.eliminate_nonproductive()
        steps.append(("Step 4: Eliminate non-productive symbols", g4))

        g5 = g4.to_cnf()
        steps.append(("Step 5: Chomsky Normal Form", g5))

        return steps
