"""
Propositional Logic Knowledge Base with Resolution Refutation.

Variables:
  P_r_c  → Pit at (r,c)
  W_r_c  → Wumpus at (r,c)
  B_r_c  → Breeze at (r,c)
  S_r_c  → Stench at (r,c)
  OK_r_c → Cell (r,c) is safe

CNF Clause = frozenset of literals.
A literal is a string like "P_1_2" (positive) or "-P_1_2" (negative).
"""

from itertools import combinations


def neg(lit: str) -> str:
    """Negate a literal."""
    return lit[1:] if lit.startswith("-") else "-" + lit


def resolve(ci: frozenset, cj: frozenset) -> list[frozenset | None]:
    """
    Resolve two clauses. Returns list of resolvents (may include None = contradiction).
    A resolvent of None means the empty clause was derived (contradiction found).
    """
    resolvents = []
    for lit in ci:
        if neg(lit) in cj:
            new_clause = (ci - {lit}) | (cj - {neg(lit)})
            # Tautology check: if both p and -p in new_clause, discard
            tautology = any(neg(l) in new_clause for l in new_clause if not l.startswith("-"))
            if not tautology:
                resolvents.append(frozenset(new_clause) if new_clause else None)
    return resolvents


class KnowledgeBase:
    def __init__(self):
        self.clauses: set[frozenset] = set()
        self.inference_steps = 0
        self.log: list[str] = []

    def tell(self, clause: frozenset):
        """Add a clause to the KB."""
        if clause not in self.clauses:
            self.clauses.add(clause)

    def tell_percepts(self, row: int, col: int, breeze: bool, stench: bool, rows: int, cols: int):
        """
        Update KB with percepts at (row, col).
        Encodes biconditional axioms as CNF clauses.
        """
        cell = f"{row}_{col}"
        neighbors = self._get_neighbors(row, col, rows, cols)

        if breeze:
            # B_r_c is TRUE → at least one neighbor has a pit
            # B_r_c ⇒ (P_n1 ∨ P_n2 ∨ ...)
            self.tell(frozenset([f"B_{cell}"]))
            if neighbors:
                self.tell(frozenset([f"P_{r}_{c}" for r, c in neighbors]))
        else:
            # ¬B_r_c → no adjacent pits
            self.tell(frozenset([f"-B_{cell}"]))
            for nr, nc in neighbors:
                self.tell(frozenset([f"-P_{nr}_{nc}"]))

        if stench:
            self.tell(frozenset([f"S_{cell}"]))
            if neighbors:
                self.tell(frozenset([f"W_{r}_{c}" for r, c in neighbors]))
        else:
            self.tell(frozenset([f"-S_{cell}"]))
            for nr, nc in neighbors:
                self.tell(frozenset([f"-W_{nr}_{nc}"]))

        # Each neighbor's pit/wumpus implies breeze/stench at this cell
        for nr, nc in neighbors:
            n = f"{nr}_{nc}"
            # P_neighbor ⇒ B_cell  →  (¬P_neighbor ∨ B_cell)
            self.tell(frozenset([f"-P_{n}", f"B_{cell}"]))
            # W_neighbor ⇒ S_cell  →  (¬W_neighbor ∨ S_cell)
            self.tell(frozenset([f"-W_{n}", f"S_{cell}"]))

    def tell_safe(self, row: int, col: int):
        """Assert that cell (row, col) is safe (no pit, no wumpus)."""
        self.tell(frozenset([f"-P_{row}_{col}"]))
        self.tell(frozenset([f"-W_{row}_{col}"]))

    def tell_visited(self, row: int, col: int):
        """Mark cell as visited (therefore safe)."""
        self.tell_safe(row, col)

    def ask_safe(self, row: int, col: int) -> tuple[bool, int]:
        """
        Use Resolution Refutation to prove that (row,col) is safe.
        Proves: ¬P_r_c ∧ ¬W_r_c by refuting P_r_c and W_r_c separately.
        Returns (is_safe, steps_taken).
        """
        steps_before = self.inference_steps
        no_pit = self._resolution_refutation(f"P_{row}_{col}")
        no_wumpus = self._resolution_refutation(f"W_{row}_{col}")
        steps = self.inference_steps - steps_before
        return (no_pit and no_wumpus), steps

    def _resolution_refutation(self, literal: str) -> bool:
        """
        Prove ¬literal by refutation: add {literal} to KB and try to derive empty clause.
        Returns True if contradiction found (literal is provably false).
        """
        # Working set = KB ∪ {literal}
        working = set(self.clauses)
        working.add(frozenset([literal]))

        new_clauses: set[frozenset] = set()

        while True:
            clause_list = list(working)
            found_contradiction = False

            for i in range(len(clause_list)):
                for j in range(i + 1, len(clause_list)):
                    self.inference_steps += 1
                    resolvents = resolve(clause_list[i], clause_list[j])
                    for r in resolvents:
                        if r is None:
                            # Empty clause → contradiction → literal is provably false
                            return True
                        if r not in working and r not in new_clauses:
                            new_clauses.add(r)

            if not new_clauses:
                return False  # No new clauses → can't prove

            # Prune: if new clauses are all already subsumed, stop
            added = False
            for c in new_clauses:
                if c not in working:
                    working.add(c)
                    added = True
            new_clauses.clear()

            if not added:
                return False

    def _get_neighbors(self, row: int, col: int, rows: int, cols: int) -> list[tuple]:
        neighbors = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                neighbors.append((nr, nc))
        return neighbors

    def reset(self):
        self.clauses.clear()
        self.inference_steps = 0
        self.log.clear()
