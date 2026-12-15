# [FILENAME]: stack.py
from copy import deepcopy
from model.constant_keywords import INIT_STACK

class Stack:
    def __init__(self) -> None:
        self.items:list[str] = [INIT_STACK]

    def push(self, sym:str) -> None:
        self.items.append(sym)

    def pop(self) -> str:
        return self.items.pop()

    def top(self) -> str:
        return self.items[-1]

    def is_empty(self) -> bool:
        return not self.items

    def copy(self) -> "Stack":
        return deepcopy(self)