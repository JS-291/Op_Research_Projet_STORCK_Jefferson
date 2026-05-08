def detect_negative_cycle(n: int, edges: list[tuple]) -> tuple[bool, list]:
    INF = float('inf')

    # Virtual source
    total = n + 1
    virtual = n

    dist   = [INF] * total
    parent = [-1]  * total
    dist[virtual] = 0

    # Build full edge list
    full_edges = list(edges)
    for v in range(n):
        full_edges.append((virtual, v, 0))

    # Bellman-Ford
    last_relaxed = -1
    for i in range(total):          # total iterations
        last_relaxed = -1
        for u, v, cost in full_edges:
            if dist[u] < INF and dist[u] + cost < dist[v]:
                dist[v] = dist[u] + cost
                parent[v] = u
                last_relaxed = v

    if last_relaxed == -1:
        return False, []

    v = last_relaxed
    for _ in range(total):
        v = parent[v]

    cycle = []
    start = v
    node  = v
    while True:
        cycle.append(node)
        node = parent[node]
        if node == start:
            break
    cycle.append(start)
    cycle.reverse()

    # Filter out the virtual node
    cycle = [x for x in cycle if x != virtual]

    return True, cycle