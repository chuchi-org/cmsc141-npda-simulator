# [FILENAME]: samples.py
# [DESC]:     hardcoded machines with the strings they should accept / reject

from model.npda import NPDA, EMPTY_STACK
from model.state import State
from model.constant_keywords import EPSILON

def build_0n1n(accept_by: str) -> NPDA:
    # accepts 0^n 1^n for n >= 1
    q0, q1, q2 = State("q0"), State("q1"), State("q2")
    q0.set_next("0", "Z0", q0, ["0", "Z0"])     # first 0: count it
    q0.set_next("0", "0", q0, ["0", "0"])       # more 0s: count them
    q0.set_next("1", "0", q1, [])               # first 1: remove one count
    q1.set_next("1", "0", q1, [])               # more 1s: remove one each

    if accept_by == EMPTY_STACK:
        q1.set_next(EPSILON, "Z0", q1, [])      # clear the initial symbol for an empty stack
        return NPDA(q=[q0, q1], f=[], sigma=["0", "1"], start="q0", accept_by=accept_by)

    q1.set_next(EPSILON, "Z0", q2, ["Z0"])      # go to final state
    return NPDA(q=[q0, q1, q2], f=["q2"], sigma=["0", "1"], start="q0", accept_by=accept_by)

def build_wwr(accept_by: str) -> NPDA:
    # accepts even-length palindromes w w^r over {0, 1}
    q0, q1, q2 = State("q0"), State("q1"), State("q2")
    for a in ("0", "1"):                        # stack up the first half
        q0.set_next(a,  "Z0", q0, [a, "Z0"])
        
        for X in ("0","1"):
            q0.set_next(a, X, q0, [a, X])
    
    for X in ("Z0", "0", "1"):                  # guess "this is the middle"
        q0.set_next(EPSILON, X, q1, [X])
    q1.set_next("0", "0", q1, [])               # second half must match, top first
    q1.set_next("1", "1", q1, [])

    if accept_by == EMPTY_STACK:
        q1.set_next(EPSILON, "Z0", q1, [])      # clear the initial symbol for an empty stack
        return NPDA(q=[q0, q1], f=[], sigma=["0", "1"], start="q0", accept_by=accept_by)

    q1.set_next(EPSILON, "Z0", q2, ["Z0"])      # go to final state
    return NPDA(q=[q0, q1, q2], f=["q2"], sigma=["0", "1"], start="q0", accept_by=accept_by)

# key -> (name, builder, strings to accept, strings to reject)
SAMPLES = {
    "1": ("0^n 1^n", build_0n1n,
            ["01", "0011", "000111"],
            ["", "0", "1", "10", "011", "001", "0101"]),

    "2": ("w w^R palindromes", build_wwr,
            ["", "00", "11", "0110", "1001", "010010"],
            ["0", "01", "010", "0111", "1000"]),
} 
