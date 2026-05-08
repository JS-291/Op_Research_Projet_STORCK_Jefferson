class MaxFlowGraph:
    def __init__(self, n: int):
        self.n = n # nodes
        self.graph = [[] for _ in range(n)]   # graph[u] = [arc_index, ...]
        self.edges = []                        # edges[i] = [to, cap, rev_idx]

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def add_arc(self, u: int, v: int, cap: int):
        fwd = len(self.edges)
        rev = fwd + 1
        self.edges.append([v, cap, rev])   # forward arc
        self.edges.append([u, 0,   fwd])   # reverse arc
        self.graph[u].append(fwd)
        self.graph[v].append(rev)

    # ------------------------------------------------------------------
    # DFS augmenting path
    # ------------------------------------------------------------------

    def _dfs(self, s: int, t: int):
        parent_arc = [-1]    * self.n
        visited    = [False] * self.n
        visited[s] = True
        stack = [s]

        while stack:
            u = stack.pop()
            for arc_idx in self.graph[u]:
                v, cap, _ = self.edges[arc_idx]
                if not visited[v] and cap > 0:
                    visited[v]    = True
                    parent_arc[v] = arc_idx
                    if v == t:
                        return parent_arc, visited
                    stack.append(v)

        return parent_arc, visited

    # ------------------------------------------------------------------
    # Ford-Fulkerson
    # ------------------------------------------------------------------

    def solve(self, s: int, t: int):
        total_flow = 0

        while True:
            parent_arc, visited = self._dfs(s, t)
            if not visited[t]:
                break

            # Find bottleneck along the path
            bottleneck = float('inf')
            v = t
            while v != s:
                arc_idx = parent_arc[v]
                bottleneck = min(bottleneck, self.edges[arc_idx][1])
                v = self.edges[self.edges[arc_idx][2]][0]

            # Update residual capacities
            v = t
            while v != s:
                arc_idx = parent_arc[v]
                rev_idx = self.edges[arc_idx][2]
                self.edges[arc_idx][1] -= bottleneck
                self.edges[rev_idx][1] += bottleneck
                v = self.edges[rev_idx][0]

            total_flow += bottleneck

        arc_flows = {}
        for arc_idx in range(0, len(self.edges), 2):
            rev_idx = self.edges[arc_idx][2]
            arc_flows[arc_idx] = self.edges[rev_idx][1]

        # Min cut
        _, reachable = self._dfs(s, t)
        min_cut = []
        for arc_idx in range(0, len(self.edges), 2):
            rev_idx = self.edges[arc_idx][2]
            u       = self.edges[rev_idx][0]
            v       = self.edges[arc_idx][0]
            if reachable[u] and not reachable[v]:
                original_cap = self.edges[arc_idx][1] + self.edges[rev_idx][1]
                min_cut.append((u, v, original_cap))

        return total_flow, arc_flows, min_cut


# ------------------------------------------------------------------
# Builder
# ------------------------------------------------------------------

def build_from_data(data: dict):
    n           = data["num_nodes"]
    source      = data["source"]
    sink        = data["sink"]
    start_nodes = data["start_nodes"]
    end_nodes   = data["end_nodes"]
    capacities  = data["capacities"]

    g = MaxFlowGraph(n)
    for u, v, cap in zip(start_nodes, end_nodes, capacities):
        g.add_arc(u, v, cap)

    return g, source, sink, start_nodes, end_nodes, capacities


# ------------------------------------------------------------------
# Printer
# ------------------------------------------------------------------

def print_results(total_flow, arc_flows, min_cut,
                  start_nodes, end_nodes, capacities):
    print("=" * 52)
    print(f"  MAX FLOW VALUE : {total_flow}")
    print("=" * 52)

    print("\nFlow on each arc  (u -> v : flow / capacity)")
    print("-" * 44)
    for i, (u, v, cap) in enumerate(zip(start_nodes, end_nodes, capacities)):
        arc_idx = i * 2
        flow    = arc_flows.get(arc_idx, 0)
        print(f"  Arc {i:2d}  {u} -> {v}  :  {flow:3d} / {cap:3d}")

    cut_cap = sum(c for _, _, c in min_cut)
    print("\nMin Cut arcs  (S -> T)")
    print("-" * 44)
    for u, v, cap in min_cut:
        print(f"  {u} -> {v}   capacity {cap}")
    match = "OK" if cut_cap == total_flow else "MISMATCH"
    print(f"  Total cut capacity : {cut_cap}  (= max flow {match})")
    print("=" * 52)