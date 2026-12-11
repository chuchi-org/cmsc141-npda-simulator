package model;

public class Transition {
    public static final String EPSILON = "ε";   // "read no input" symbol
    
    private final String stackTop;              // top symbol this rule needs (it gets popped)
    private final State target;                 // state to move to
    private final List<String> pushSymbols;     // index 0 ends up on top; empty list = pop only

    public Transition(String stackTop, State target, List<String> pushSymbols) {
        this.stackTop       = stackTop;
        this.target         = target;
        this.pushSymbols    = pushSymbols;
    }

    // getters
    public String getStackTop() { return stackTop; }
    public State getTarget() { return target; }
    public List<String> getPushSymbols() { return pushSymbols; }
}
