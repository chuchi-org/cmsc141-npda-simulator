package model;

public class Configuration {
    public final State state;       // where the clone is
    public final int index;         // how many input symbols it has read
    public final SLLStack stack;    // this clone's own stack

    public Configuration(State state, int index, SLLStack stack) {
        this.state = state;
        this.index = index;
        this.stack = stack;
    }
}
