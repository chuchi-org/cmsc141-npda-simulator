// [FILENAME]: State.java
package model;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class State {
	private final String name;
	/* key = input symbol ("0", "1", or epsilon); value = all rules for that symbol */
	private final Map<String, List<Transition>> next = new HashMap<>();
	
	// setter
	public State(String name) {
		this.name = name;
	}

	// getter
	public String getName() {
		return name;
	}
	
	/** stores the rule itself */
	public void addTransition(String symbol, Transition t) {
		next.computeIfAbsent(symbol, k -> new ArrayList<>()).add(t);
	}

	/** spec's delta: rules for this symbol whose required stack top matches */
	public List<Transition> delta(String symbol, String stackTop) {
		List<Transition> result = new ArrayList<>();
		for (Transition t : next.getOrDefault(symbol, List.of())) {
			if (t.getStackTop().equals(stackTop)) {
				result.add(t);
			}
		}
		return result;
	}
}
