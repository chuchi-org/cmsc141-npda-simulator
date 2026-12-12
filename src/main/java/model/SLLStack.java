// [FILENAME]: SLLStack.java
package model;

import java.util.NoSuchElementException;

public class SLLStack {
	private SLLNode topNode;
	private int size;
	
	/* default state of SLLStack */
	public SLLStack() {
		this.topNode = null;
		this.size = 0;
	}
	
	/** @return true or false depending if stack is empty */
	public Boolean isEmpty() { return size == 0; }
	
	/** @return how many items are on the stack */
	public int checkSize() { return size; }
	
	/* checks for the top item of the current stack */
	/** @return topNode's item without removing it */
	public String top() {
		if (isEmpty()) {
			throw new NoSuchElementException("stack is empty");
		}
		return topNode.getItem();
	}
	
	/* puts a new node on top that points at the old top */
	public void push(String item) {
		topNode = new SLLNode(item, topNode);
		size++;
	}
	
	/* removes and returns the top item; old nodes are left untouched */ 
	public String pop() {
		if (isEmpty()) {
			throw new NoSuchElementException("stack is empty");
		}
		
		String item = topNode.getItem();
		topNode 	= topNode.getNext();
		size--;
		return item;
	}

	/* new stack object over the same (never-changing) nodes, so it is cheap and safe */
	public SLLStack copy() {
		SLLStack c  = new SLLStack();
		c.topNode	= this.topNode;
		c.size		= this.size;
		return c;
	}
}