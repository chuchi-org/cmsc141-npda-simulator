// [FILENAME]: SLLNode.java
package model;

public class SLLNode {
	private final String item;				// stack symbol is stored here
	private final SLLNode next;			// node below this one (null at the bottom)
	
	public SLLNode(String item, SLLNode next) {
		this.item = item;
		this.next = next;
	}
	
	// +--- getters ---+
	public String  getItem() { return item; }
	public SLLNode getNext() { return next; }
}