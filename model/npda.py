# [FILENAME]: npda.py
# [DESC]:     houses npda creation and access logic

from copy import deepcopy
from model.constant_keywords import DEFAULT_SIGMA, EPSILON
from model.state import State
from model.stack import Stack

class NPDA:
    def __init__(self,
            q:list[State],                  # set of states
            f:list[str],                    # set of final states
            sigma:list[str] | None = None,
            start:str | None = None
    ) -> None:
        self.sigma:list[str] = list(DEFAULT_SIGMA)
        self.q:list[State] = deepcopy(q)    # one call, so links between states survive
        self.f:list[str] = list(f)          # names of the final states
        self.start:State = self.find_start(start)
        self.stack: Stack = Stack()         # Z0 on top

    def find_start(self, start:str|None) -> State:
        if not self.q:
            raise ValueError("NPDA state list 'q' cannot be empty.")

        if start is None:
            return self.q[0]

        for state in self.q:
            if state.name == start:
                return state

        raise ValueError(f"Start state '{start}' was not found in 'q'.")

    # TODO
    def delta(self, config):
        ...

    # TODO
    def accepts(self, string:str) -> bool:
        ...