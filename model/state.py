# [FILENAME]: state.py

class State:
    def __init__(self, name:str) -> None:
        self.name:str = name
        # δ(q, a, X) = {(p1, Y1), (p2, Y2), ...}
        # key:   (a, X)        -> (a=input symbol (or ε), X=stack top)
        # value: [(p, Y), ...] -> [(p=next state, Y=string to push), ...]
        self.next:dict[tuple[str, str], list[tuple["State", list[str]]]] = {}

    def set_next(self, a:str, X:str, p:"State", Y:list[str]) -> None:
        self.next.setdefault((a, X), []).append((p, Y))

    def delta(self, a:str, X:str,) -> list[tuple["State", list[str]]]:
        return self.next.get((a, X), [])