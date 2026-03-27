
def is_conflict(op1, op2):
    """
    Checks if two operations are in conflict.
    Conflict conditions:
    1. They belong to different transactions (op1[0] != op2[0]).
    2. They access the same data item (op1[2] == op2[2]).
    3. At least one of them is a 'write' operation.
    """
    # op1[0] is transaction ID, op1[1] is operation type, op1[2] is data item
    return (
        op1[2] == op2[2] and  # same data item
        op1[0] != op2[0] and  # different transactions
        ("write" in (op1[1], op2[1])) # at least one is a write
    )

def build_precedence_graph(schedule):
    """
    Builds a precedence graph (also known as a serialization graph).
    Nodes are unique transaction IDs from the schedule.
    An edge from Ti to Tj exists if Ti conflicts with Tj and Ti occurs before Tj.
    """
    # Extract unique transactions to create graph nodes
    transactions = sorted(list(set(op[0] for op in schedule)))
    graph = {tx: set() for tx in transactions}
    
    # Iterate through the schedule to find pairs of operations (op1, op2)
    # where op1 occurs before op2.
    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            op1 = schedule[i]
            op2 = schedule[j]
            
            # If they conflict, add a directed edge from Ti to Tj
            if is_conflict(op1, op2):
                graph[op1[0]].add(op2[0])
                
    return graph

def has_cycle(graph):
    """
    Detects if there's a cycle in the directed precedence graph using Depth-First Search (DFS).
    A cycle in the precedence graph means the schedule is not conflict-serializable.
    """
    visited = set()
    stack = set() # To keep track of nodes in the current recursion path

    def dfs(node):
        if node in stack:
            return True # Cycle detected: we've hit a node currently in the recursion stack
        if node in visited:
            return False # Already processed this node and its descendants

        visited.add(node)
        stack.add(node)
        
        # Recurse for all neighbors
        for neighbor in graph.get(node, []):
            if dfs(neighbor):
                return True
        
        # Backtrack: remove from stack as we finish processing this branch
        stack.remove(node)
        return False

    # Check for cycles starting from each node in the graph
    for node in graph:
        if dfs(node):
            return True
            
    return False

def analyze_schedule(schedule):
    """
    Main function to analyze a schedule for conflict-serializability.
    """
    print(f"--- Analyzing Schedule ---")
    for op in schedule:
        print(f"  {op}")
    
    # Step 1: Build the precedence graph
    graph = build_precedence_graph(schedule)
    print(f"\nPrecedence Graph: {graph}")
    
    # Step 2: Check for cycles in the graph
    cycle_found = has_cycle(graph)
    
    if cycle_found:
        print("\nResult: Cycle detected! The schedule is NOT conflict-serializable.")
    else:
        print("\nResult: No cycles found. The schedule IS conflict-serializable.")
        
    return cycle_found

# Example usage provided by the user
if __name__ == "__main__":
    # Test case 1: Non-serializable schedule (example from user)
    # T1: R(X), T2: R(X), T1: W(X), T2: W(X)
    # Conflicts: 
    # (T1, R, X) -> (T2, W, X) => Edge T1 -> T2
    # (T2, R, X) -> (T1, W, X) => Edge T2 -> T1 (Cycle!)
    schedule1 = [
        ("T1", "read", "X"),
        ("T2", "read", "X"),
        ("T1", "write", "X"),
        ("T2", "write", "X")
    ]
    analyze_schedule(schedule1)
    
    print("\n" + "="*30 + "\n")
    
    # Test case 2: Serializable schedule
    # T1: R(X), T1: W(X), T2: R(X), T2: W(X)
    # Conflicts:
    # (T1, W, X) -> (T2, R, X) => Edge T1 -> T2
    # (T1, W, X) -> (T2, W, X) => Edge T1 -> T2
    # Result: T1 -> T2 (No cycle)
    schedule2 = [
        ("T1", "read", "X"),
        ("T1", "write", "X"),
        ("T2", "read", "X"),
        ("T2", "write", "X")
    ]
    analyze_schedule(schedule2)
