# [FILENAME]: appcontroller.py
# [DESC]:     we can choose if we can simulate using hardcoded transition functions or create manually

from model.npda import NPDA, EMPTY_STACK, FINAL_STATE
from model.state import State
from model.constant_keywords import EPSILON, DEFAULT_SIGMA
from app.samples import SAMPLES

# constants
EXIT:int             = 0
MANUAL_OPTION:int    = 1
TESTCASES_OPTION:int = 2

MODES = {"1": ("empty_stack", EMPTY_STACK), "2": ("final_state", FINAL_STATE)}
QUIT_WORD = ":q"

# --------- helpers ----------
def _ask_mode() -> tuple[str, str] | None:
    print("Acceptance mode:")
    for key, (name, _) in MODES.items():
        print(f"    [{key}] {name}")
    return MODES.get(input("Choose: ").strip())

def _simulate(machine: NPDA) -> None:
    # free-play loop: type strings, see ACCEPT/REJECT and the winning trace
    print(f"Type a string over {machine.sigma} (blank = ε, '{QUIT_WORD}' to go back).")
    while True:
        w = input("string >").strip()
        if w == QUIT_WORD:
            return
        try:
            ok, trace = machine.run(w)
        except ValueError as e:
            print("Error:", e)
            continue
        print("ACCEPT" if ok else "REJECT")
        for step in trace:
            print(" ", step)

# ---------- option 1: manual ----------
def _read_machine() -> NPDA | None:
    names = input("State names (space separated, e.g. q0 q1 q2): ").split()
    if not names:
        print("You need at least one state.")
        return None
    states = {n: State(n) for n in names}

    start = input(f"Start state [{names[0]}]: ").strip() or names[0]
    
    raw = input(f"Alphabet (space separated) [default: {' '.join(DEFAULT_SIGMA)}]: ").split()
    sigma = raw or None                     # blank means use default
    alphabet = sigma or list(DEFAULT_SIGMA) # used for checking transitions below

    mode = _ask_mode()
    if mode is None:
        print("Unknown mode.")
        return None

    finals: list[str] = []
    if mode[1] == FINAL_STATE:
        finals = input("Final states (space separated): ").split()

    print("Enter transitions, one per line:  from read pop to push")
    print("  read: a symbol or 'eps'   push: symbols separated by commas, bottom to top,")
    print("  or '-' to push nothing.   Example: q0 0 Z0 q0 Z0,0")
    print("  Leave the line blank when done.")

    while True:
        line = input("transition > ").strip()
        if not line:
            break

        parts = line.split()
        if len(parts) != 5:
            print("Need exactly 5 parts: from read pop to push")
            continue

        src, a , X, dst, push = parts
        if src not in states or dst not in states:
            print("Unknown state name.")
            continue
        a = EPSILON if a in ("eps", EPSILON) else a

        if a != EPSILON and a not in alphabet:
            print(f"Symbol '{a}' is not in the alphabet {alphabet}.")
            continue

        Y = [] if push == "-" else push.split(",")
        states[src].set_next(a, X, states[dst], Y)

    try:
        return NPDA(q=list(states.values()), f=finals, sigma=sigma,
                    accept_by=mode[1], start=start)

    except ValueError as e:
        print("Could not build the machine: ", e)
        return None

def _manual() -> None:
    machine = _read_machine()
    if machine is not None:
        _simulate(machine)


#  ---------- option 2: hardcoded test cases ----------
def _testcases() -> None:
    print("test machine:")
    
    for key, (name, *_rest) in SAMPLES.items():
        print(f"    [{key}] {name}")
    
    sample = SAMPLES.get(input("Choose: ").strip())
    mode = _ask_mode()
    if sample is None or mode is None:
        print("Unknown choice.")
        return

    name, builder, accepts, rejects = sample
    machine = builder(mode[1])
    print(f"\n{name}, accepting by {mode[0]}")

    passed = 0
    cases = [(w, True) for w in accepts] + [(w,False) for w in rejects]

    for w, expected in cases:
        got = machine.accepts(w)
        good = got == expected
        passed += good
        print(f"  {'PASS' if good else 'FAIL'}  {w or 'ε'!r:10} "
                f"expected {'ACCEPT' if expected else 'REJECT'}, "
                f"got {'ACCEPT' if got else 'REJECT'}")
    
    print(f"{passed}/{len(cases)} passed\n")

    _simulate(machine)


# ---------- main menu ----------
def run():
    print("Welcome")
    while True:
        print("[1] manual")
        print("[2] test cases")
        print("[0] exit")
        
        raw = input("Choose: ").strip()
        choice = int(raw) if raw.isdigit() else -1

        if choice == EXIT:
            print("Goodbye")
            break
        
        elif choice == MANUAL_OPTION:
            _manual()

        elif choice == TESTCASES_OPTION:
            _testcases()

        else:
            print("Please choose  0, 1, or 2.")
