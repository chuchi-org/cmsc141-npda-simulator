import pytest
from model.stack import Stack
from model.state import State
from model.npda import NPDA, EMPTY_STACK, FINAL_STATE
from model.constant_keywords import EPSILON
from app.samples import SAMPLES, build_0n1n

MODES = [EMPTY_STACK, FINAL_STATE]


# ---------------- Stack ----------------
def test_stack_starts_with_z0():
    assert Stack().items == ["Z0"]

def test_stack_push_pop_order():
    s = Stack(); s.push("A"); s.push("B")
    assert s.pop() == "B" and s.pop() == "A"

def test_stack_copy_is_independent():
    a = Stack(); b = a.copy()
    b.push("0")
    assert a.items == ["Z0"] and b.items == ["Z0", "0"]


# ---------------- State ----------------
def test_state_collects_multiple_options():
    q0, q1, q2 = State("q0"), State("q1"), State("q2")
    q0.set_next("0", "Z0", q1, ["Z0"])
    q0.set_next("0", "Z0", q2, [])
    assert len(q0.delta("0", "Z0")) == 2        # same (a, X), two choices

def test_state_unknown_transition_is_empty():
    assert State("q0").delta("0", "Z0") == []


# ---------------- push order ----------------
def test_push_order_last_symbol_on_top():
    q0, q1 = State("q0"), State("q1")
    q0.set_next("0", "Z0", q1, ["Z0", "A"])
    m = NPDA(q=[q0, q1], f=["q1"], accept_by=FINAL_STATE, start="q0")
    nxt = m.delta((m.start, "0", m.stack.copy()))
    assert nxt[0][2].items == ["Z0", "A"]       # A is last, so A is on top


# ---------------- sample machines, both modes ----------------
CASES = [
    (name, builder, w, expected, mode)
    for (name, builder, accepts, rejects) in SAMPLES.values()
    for mode in MODES
    for w, expected in [(w, True) for w in accepts] + [(w, False) for w in rejects]
]

@pytest.mark.parametrize("name,builder,w,expected,mode", CASES)
def test_samples(name, builder, w, expected, mode):
    assert builder(mode).accepts(w) == expected


# ---------------- trace output ----------------
def test_trace_starts_at_start_and_ends_empty():
    ok, trace = build_0n1n(EMPTY_STACK).run("01")
    assert ok
    assert trace[0].startswith("(q0")
    assert "(empty)" in trace[-1]

def test_reject_gives_empty_trace():
    ok, trace = build_0n1n(EMPTY_STACK).run("011")
    assert not ok and trace == []


# ---------------- the two modes are really different rules ----------------
def test_empty_stack_mode_needs_z0_removed():
    q0 = State("q0")                            # reads 0 but never removes Z0
    q0.set_next("0", "Z0", q0, ["Z0"])
    m = NPDA(q=[q0], f=[], accept_by=EMPTY_STACK, start="q0")
    assert not m.accepts("0")                   # Z0 is still on the table

def test_final_state_mode_ignores_leftover_stack():
    q0, q1 = State("q0"), State("q1")
    q0.set_next("0", "Z0", q1, ["Z0", "A"])     # leaves A and Z0 on the pile
    m = NPDA(q=[q0, q1], f=["q1"], accept_by=FINAL_STATE, start="q0")
    assert m.accepts("0")                       # finish room reached; pile doesn't matter

def test_final_state_requires_all_input_read():
    q0 = State("q0")
    m = NPDA(q=[q0], f=["q0"], accept_by=FINAL_STATE, start="q0")
    assert m.accepts("")
    assert not m.accepts("0")                   # q0 is final, but input is left over


# ---------------- sigma (input alphabet) ----------------
def test_default_sigma_is_0_and_1():
    m = NPDA(q=[State("q0")], f=[], accept_by=EMPTY_STACK)
    assert m.sigma == ["0", "1"]

def test_custom_sigma_stored():
    q0 = State("q0")
    q0.set_next("a", "Z0", q0, ["Z0"])
    m = NPDA(q=[q0], f=[], sigma=["a", "b"], accept_by=EMPTY_STACK)
    assert m.sigma == ["a", "b"]

def test_sigma_is_third_positional_parameter():
    q0 = State("q0")
    q0.set_next("a", "Z0", q0, ["Z0"])
    m = NPDA([q0], ["q0"], ["a", "b"], accept_by=FINAL_STATE)   # q, f, sigma as in the PDF
    assert m.sigma == ["a", "b"]

def test_custom_alphabet_machine_runs():
    q0 = State("q0")
    q0.set_next("a", "Z0", q0, ["Z0"])
    m = NPDA(q=[q0], f=["q0"], sigma=["a", "b"], accept_by=FINAL_STATE, start="q0")
    assert m.accepts("aaa")
    with pytest.raises(ValueError):
        m.accepts("0")                          # '0' is not in this machine's sigma

def test_epsilon_not_allowed_in_sigma():
    with pytest.raises(ValueError):
        NPDA(q=[State("q0")], f=[], sigma=["0", EPSILON], accept_by=EMPTY_STACK)

def test_duplicate_sigma_symbols_rejected():
    with pytest.raises(ValueError):
        NPDA(q=[State("q0")], f=[], sigma=["0", "0"], accept_by=EMPTY_STACK)

def test_multichar_sigma_symbol_rejected():
    with pytest.raises(ValueError):
        NPDA(q=[State("q0")], f=[], sigma=["00", "1"], accept_by=EMPTY_STACK)


# ---------------- constructor validation ----------------
@pytest.mark.parametrize("f", [[], None])
def test_final_state_mode_requires_final_states(f):
    with pytest.raises(ValueError):
        NPDA(q=[State("q0")], f=f, accept_by=FINAL_STATE)

def test_empty_stack_mode_rejects_nonempty_final_states():
    with pytest.raises(ValueError):
        NPDA(q=[State("q0")], f=["q0"], accept_by=EMPTY_STACK)

@pytest.mark.parametrize("f", [[], None])
def test_empty_stack_mode_accepts_no_final_states(f):