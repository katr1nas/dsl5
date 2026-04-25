"""
Lab 5 — Chomsky Normal Form | Variant 2
Demo / test runner
"""

from grammar_cnf import Grammar

DIVIDER = "─" * 62


# ── Variant 2 grammar ─────────────────────────────────────────────────────────
# G = (VN, VT, P, S)
# VN = {S, A, B, C, D}
# VT = {a, b}
# Productions:
#  1. S → a B
#  2. S → b A
#  3. A → B
#  4. A → b
#  5. A → a D
#  6. A → A S
#  7. A → b A A B
#  8. A → ε
#  9. B → b
# 10. B → b S
# 11. C → A B
# 12. D → B B

VARIANT2 = Grammar(
    vn={"S", "A", "B", "C", "D"},
    vt={"a", "b"},
    productions={
        "S": [["a", "B"], ["b", "A"]],
        "A": [["B"], ["b"], ["a", "D"], ["A", "S"], ["b", "A", "A", "B"], []],
        "B": [["b"], ["b", "S"]],
        "C": [["A", "B"]],
        "D": [["B", "B"]],
    },
    start="S",
)


def print_grammar(label: str, g: Grammar) -> None:
    print(f"\n{DIVIDER}")
    print(f"  {label}")
    print(DIVIDER)
    print(g)


def run_variant2() -> None:
    print("  LAB 5 — Chomsky Normal Form  |  Variant 2")
    print("  Course: Formal Languages & Finite Automata")

    print_grammar("Original Grammar", VARIANT2)

    for label, grammar in VARIANT2.to_cnf_verbose():
        print_grammar(label, grammar)


def run_custom_grammar(grammar: Grammar, title: str = "Custom Grammar") -> None:
    """
    Bonus: accepts any grammar and converts it to CNF.
    """
    print("\n" + "=" * 62)
    print(f"  {title}")
    print("=" * 62)
    print_grammar("Input Grammar", grammar)
    for label, g in grammar.to_cnf_verbose():
        print_grammar(label, g)


if __name__ == "__main__":
    run_variant2()

    # ── Bonus: demonstrate with a second custom grammar ───────────────────────
    print("  BONUS — Custom grammar (Variant 1 from the handout)")


    VARIANT1 = Grammar(
        vn={"S", "A", "B", "C", "D", "E"},
        vt={"a", "b"},
        productions={
            "S": [["a", "B"], ["A", "C"]],
            "A": [["a"], ["A", "S", "C"], ["B", "C"], ["a", "D"]],
            "B": [["b"], ["b", "S"]],
            "C": [[], ["B", "A"]],
            "D": [["a", "b", "C"]],
            "E": [["a", "B"]],
        },
        start="S",
    )
    run_custom_grammar(VARIANT1, "Bonus — Variant 1 Grammar")
