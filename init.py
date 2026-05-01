"""
Wumpus World Environment and Agent.
"""

import random
from knowledge_base import KnowledgeBase


class WumpusWorld:

    CELL_UNKNOWN  = "unknown"
    CELL_SAFE     = "safe"
    CELL_VISITED  = "visited"
    CELL_PIT      = "pit"
    CELL_WUMPUS   = "wumpus"
    CELL_GOLD     = "gold"

    def __init__(self, rows: int, cols: int, num_pits: int = None):
        self.rows = rows
        self.cols = cols
        self.num_pits = num_pits if num_pits else max(1, (rows * cols) // 6)

        self.pits: set[tuple]    = set()
        self.wumpus: tuple       = None
        self.gold: tuple         = None
        self.agent_pos: tuple    = (0, 0)
        self.agent_alive: bool   = True
        self.gold_grabbed: bool  = False
        self.score: int          = 0
        self.steps: int          = 0

        self.kb = KnowledgeBase()
        self.revealed: dict      = {}
        self.agent_path: list    = []
        self.event_log: list     = []
        self.current_percepts: list = []

        self.last_pos = None   # ✅ ADDED (loop prevention)

        self._place_hazards()
        self._init_agent()

    def _place_hazards(self):
        available = [(r, c) for r in range(self.rows) for c in range(self.cols)
                     if (r, c) != (0, 0)]
        random.shuffle(available)

        for i in range(min(self.num_pits, len(available) - 2)):
            self.pits.add(available[i])

        self.wumpus = available[self.num_pits]
        self.gold   = available[self.num_pits + 1]

    def _init_agent(self):
        r, c = self.agent_pos
        self.agent_path = [(r, c)]
        self.kb.tell_safe(r, c)
        self.kb.tell_visited(r, c)
        self.revealed[(r, c)] = self.CELL_VISITED

        percepts = self._get_percepts(r, c)
        self.current_percepts = percepts

        self.kb.tell_percepts(r, c, "Breeze" in percepts, "Stench" in percepts, self.rows, self.cols)
        self.event_log.append(f"Agent starts at ({r},{c}). Percepts: {percepts or ['None']}")

    def _get_percepts(self, row: int, col: int) -> list[str]:
        percepts = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = row+dr, col+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if (nr, nc) in self.pits:
                    if "Breeze" not in percepts:
                        percepts.append("Breeze")
                if (nr, nc) == self.wumpus:
                    if "Stench" not in percepts:
                        percepts.append("Stench")
        if (row, col) == self.gold and not self.gold_grabbed:
            percepts.append("Glitter")
        return percepts

    def get_state(self) -> dict:
        grid = []
        for r in range(self.rows):
            row_data = []
            for c in range(self.cols):
                cell = {
                    "row": r, "col": c,
                    "status": self.revealed.get((r,c), self.CELL_UNKNOWN),
                    "is_agent": (r,c) == self.agent_pos and self.agent_alive,
                    "has_gold": (r,c) == self.gold and not self.gold_grabbed,
                    "is_pit": False,
                    "is_wumpus": False,
                }
                s = self.revealed.get((r,c), "")
                if s == self.CELL_PIT:
                    cell["is_pit"] = True
                if s == self.CELL_WUMPUS:
                    cell["is_wumpus"] = True
                row_data.append(cell)
            grid.append(row_data)

        return {
            "rows": self.rows,
            "cols": self.cols,
            "grid": grid,
            "agent_pos": list(self.agent_pos),
            "agent_alive": self.agent_alive,
            "gold_grabbed": self.gold_grabbed,
            "score": self.score,
            "steps": self.steps,
            "inference_steps": self.kb.inference_steps,
            "current_percepts": self.current_percepts,
            "event_log": self.event_log[-20:],
            "game_over": not self.agent_alive or self.gold_grabbed,
            "kb_clauses": len(self.kb.clauses),
        }

    def agent_step(self) -> dict:

        if not self.agent_alive or self.gold_grabbed:
            return self.get_state()

        r, c = self.agent_pos

        if "Glitter" in self.current_percepts:
            self.gold_grabbed = True
            self.score += 1000
            self.event_log.append(f"🏆 Gold grabbed at ({r},{c})! Score: {self.score}")
            return self.get_state()

        neighbors = self._neighbors(r, c)
        unvisited = [(nr, nc) for nr, nc in neighbors if (nr, nc) not in self.revealed]

        safe_moves   = []
        unsafe_moves = []

        for nr, nc in unvisited:
            is_safe, steps = self.kb.ask_safe(nr, nc)
            if is_safe:
                safe_moves.append((nr, nc))
                self.revealed[(nr, nc)] = self.CELL_SAFE
            else:
                unsafe_moves.append((nr, nc))

        chosen = None
        move_reason = ""

        if safe_moves:
            filtered = [m for m in safe_moves if m != self.last_pos]
            chosen = random.choice(filtered if filtered else safe_moves)
            move_reason = f"KB proved ({chosen[0]},{chosen[1]}) safe via resolution"

        else:
            visited_safe = [(nr, nc) for nr, nc in neighbors
                            if self.revealed.get((nr, nc)) in (self.CELL_VISITED, self.CELL_SAFE)]

            if visited_safe:
                filtered = [m for m in visited_safe if m != self.last_pos]
                chosen = random.choice(filtered if filtered else visited_safe)
                move_reason = f"Strategic backtracking to ({chosen[0]},{chosen[1]})"

            elif unvisited:
                chosen = random.choice(unvisited)
                move_reason = f"No proven-safe moves; exploring ({chosen[0]},{chosen[1]})"

        if chosen is None:
            self.event_log.append("No valid moves. Agent is stuck.")
            return self.get_state()

        self._move_agent(chosen[0], chosen[1], move_reason)
        return self.get_state()

    def _move_agent(self, nr: int, nc: int, reason: str):
        self.steps += 1
        self.score -= 1

        self.last_pos = self.agent_pos   
        self.agent_pos = (nr, nc)
        self.agent_path.append((nr, nc))

        if (nr, nc) in self.pits:
            self.agent_alive = False
            self.score -= 1000
            self.revealed[(nr, nc)] = self.CELL_PIT
            self.kb.tell(frozenset([f"P_{nr}_{nc}"]))
            self.event_log.append(f"💀 Fell into pit at ({nr},{nc})! Score: {self.score}")
            self.current_percepts = ["DEAD"]
            return

        if (nr, nc) == self.wumpus:
            self.agent_alive = False
            self.score -= 1000
            self.revealed[(nr, nc)] = self.CELL_WUMPUS
            self.kb.tell(frozenset([f"W_{nr}_{nc}"]))
            self.event_log.append(f"💀 Eaten by Wumpus at ({nr},{nc})! Score: {self.score}")
            self.current_percepts = ["DEAD"]
            return

        self.revealed[(nr, nc)] = self.CELL_VISITED
        self.kb.tell_visited(nr, nc)

        percepts = self._get_percepts(nr, nc)
        self.current_percepts = percepts

        self.kb.tell_percepts(nr, nc, "Breeze" in percepts, "Stench" in percepts, self.rows, self.cols)

        self.event_log.append(f"→ Moved to ({nr},{nc}). {reason}. Percepts: {percepts or ['None']}")

    def _neighbors(self, r: int, c: int) -> list[tuple]:
        result = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                result.append((nr, nc))
        return result

    def reveal_all(self) -> dict:
        for r, c in self.pits:
            if self.revealed.get((r,c)) != self.CELL_VISITED:
                self.revealed[(r,c)] = self.CELL_PIT
        if self.wumpus:
            r, c = self.wumpus
            if self.revealed.get((r,c)) != self.CELL_VISITED:
                self.revealed[(r,c)] = self.CELL_WUMPUS
        return self.get_state()