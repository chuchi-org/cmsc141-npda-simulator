# [FILENAME]: npda.py
# [DESC]:     houses npda creation and access logic

from copy import deepcopy
from model.constant_keywords import DEFAULT_SIGMA, EPSILON, EMPTY_STACK, FINAL_STATE
from model.state import State
from model.stack import Stack

class NPDA:
    MAX_STACK = 1000                        # ceiling that stops runaway ε-loops that keep stacking

    def __init__(self,
            q:list[State],                  # list of states
            f:list[str] | None,             # names of final states (None becomes [])
            sigma:list[str] | None,         # default: DEFAULT_SIGMA = binary alphabet
            *, # -------------------------- # everything below must be passed by name
            accept_by: str,                # required: no default accepting method             
            start:str|None = None
    ) -> None:
        if accept_by not in (EMPTY_STACK, FINAL_STATE):
            raise ValueError(f"accept_by must be '{EMPTY_STACK}' or '{FINAL_STATE}'.")
        self.accept_by: str = accept_by
        self.sigma:list[str] = list(sigma) if sigma else list(DEFAULT_SIGMA)
        self.q:list[State] = deepcopy(q)            # one call, so links between states survive
        self.f:list[str] = list(f) if f else []     # names of the final states, None becomes an empty list
        self.start:State = self.find_start(start)
        self.stack: Stack = Stack()                 # Z0 on top
        self._validate()

    def find_start(self, start:str|None) -> State:
        if not self.q:
            # if `q` is empty
            raise ValueError("NPDA state list 'q' cannot be empty.")

        if start is None:
            # if `q` is not empty but no start state specified,
            # `start` = the state at index-0 of `q`
            return self.q[0]

        for state in self.q:
            # iteratively look for a "start" state in `q`
            if state.name == start:
                return state

        # if `q` is empty, but "start" state is missing
        raise ValueError(f"Start state '{start}' was not found in 'q'.")

    def _validate(self) -> None:
        if EPSILON in self.sigma:
            raise ValueError("sigma must not contain the epsilon symbol.")
        if len(set(self.sigma)) != len(self.sigma):
            raise ValueError("sigma has duplicate symbols.")
        if any(len(s) != 1 for s in self.sigma):
            raise ValueError("every sigma symbol must be a single character.")

        names = {s.name for s in self.q}

        # mode and final states must agree
        if self.accept_by == FINAL_STATE and not self.f:
            raise ValueError("final_state and mode needs at least one final state in f.")

        if self.accept_by == EMPTY_STACK and self.f:
            raise ValueError(
                "empty_stack mode ignores final states, but f is not empty."
                "Pass f=[] (or f=None), or switch to final_state mode."
            )
        
        bad_final = [n for n in self.f if n not in names]
        if bad_final:
            raise ValueError(f"Final states {bad_final} are not in q.")

        for state in self.q:
            for (a, _X) in state.next:
                if a != EPSILON and a not in self.sigma:
                    raise ValueError(
                        f"State {state.name} uses symbol '{a}', which is not in sigma."
                    )

    # did this stack succeed?
    def _accepting(self, config) -> bool:
        state, rest, stack = config
        if rest:                                        # all input must be read
            return False

        if self.accept_by == EMPTY_STACK:
            return stack.is_empty()

        return state.name in self.f

    def _step(self, p: State, rest: str, stack: Stack, Y: list[str]):
        s = stack.copy()
        s.pop()
        for sym in reversed(Y): # `Y` is reversed because SPECS say "leftmost is top"
            if sym != EPSILON:
                s.push(sym)

        return (p, rest, s)

    def delta(self, config):
        # All configurations reachable in one move from `config
        state, rest, stack = config
        
        if stack.is_empty():
            return []

        X   = stack.top()
        out = []

        if rest:                            # moves that eat one input symbol
            for p, Y in state.delta(rest[0], X):
                out.append(self._step(p, rest[1:], stack, Y))
        for p, Y in state.delta(EPSILON, X):
            out.append(self._step(p, rest, stack, Y))
        return out

    def _fmt(self, config) -> str:
        state, rest, stack = config
        shown = stack.items[::-1] or ["(empty)"]        # top first
        return f"({state.name}, {rest or EPSILON}, {shown})"
    

    def run(self, string: str):
        bad = [c for c in string if c not in self.sigma]
        if bad:
            raise ValueError(f"Symbols {bad} are not in sigma {self.sigma}.")

        first = (self.start, string, self.stack.copy())
        todo = [(first, (self._fmt(first),))]
        seen = set()

        while todo:
            config, path = todo.pop()
            state, rest, stack = config
            
            key = (state.name, rest, tuple(stack.items))
            if key in seen:
                continue
            seen.add(key)

            if self._accepting(config):
                return True, list(path)

            if len(stack.items) > self.MAX_STACK:
                continue

            for nxt in self.delta(config):
                todo.append((nxt, path + (self._fmt(nxt),)))

        return False, []

    def accepts(self, string:str) -> bool:
        return self.run(string)[0]