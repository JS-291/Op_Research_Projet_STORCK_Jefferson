import heapq
from neg_cycle import detect_negative_cycle


# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

class MinCostGraph:
    def __init__(self, n: int):
        self.n     = n
        self.graph = [[] for _ in range(n)]
        self.edges = []

    def add_arc(self, u: int, v: int, cap: int, cost: int):
        fwd = len(self.edges)
        rev = fwd + 1
        self.edges.append([v,  cap,  cost, rev])   # forward
        self.edges.append([u,  0,   -cost, fwd])   # reverse
        self.graph[u].append(fwd)
        self.graph[v].append(rev)

    # ------------------------------------------------------------------
    # Negative-cycle
    # ------------------------------------------------------------------

    def _check_no_negative_cycle(self):
        residual_edges = []
        for idx in range(len(self.edges)):
            v, cap, cost, rev = self.edges[idx]
            if cap > 0:
                u = self.edges[rev][0]
                residual_edges.append((u, v, cost))

        has_cycle, cycle = detect_negative_cycle(self.n, residual_edges)
        if has_cycle:
            raise ValueError(
                f"Negative cycle detected in residual graph: {cycle}"
            )

    # ------------------------------------------------------------------
    # Bellman-Ford
    # ------------------------------------------------------------------

    def _bellman_ford(self, s: int, t: int):
        INF        = float('inf')
        dist       = [INF] * self.n
        parent_arc = [-1]  * self.n
        dist[s]    = 0

        for _ in range(self.n - 1):
            updated = False
            for u in range(self.n):
                if dist[u] == INF:
                    continue
                for arc_idx in self.graph[u]:
                    v, cap, cost, _ = self.edges[arc_idx]
                    if cap > 0 and dist[u] + cost < dist[v]:
                        dist[v]       = dist[u] + cost
                        parent_arc[v] = arc_idx
                        updated       = True
            if not updated:
                break

        for u in range(self.n):
            if dist[u] == INF:
                continue
            for arc_idx in self.graph[u]:
                v, cap, cost, _ = self.edges[arc_idx]
                if cap > 0 and dist[u] + cost < dist[v]:
                    raise ValueError(
                        "Negative cycle detected during Bellman-Ford."
                    )

        if dist[t] == INF:
            return None, None
        return dist, parent_arc

    # ------------------------------------------------------------------
    # Dijkstra with reduced costs
    # ------------------------------------------------------------------

    def _dijkstra(self, s: int, t: int, d: list):
        INF        = float('inf')
        dist_red   = [INF] * self.n
        parent_arc = [-1]  * self.n
        dist_red[s] = 0
        heap = [(0, s)]

        while heap:
            du, u = heapq.heappop(heap)
            if du > dist_red[u]:
                continue
            for arc_idx in self.graph[u]:
                v, cap, cost, _ = self.edges[arc_idx]
                if cap <= 0:
                    continue
                # Reduced cost cR(u,v) = d[u] + c(u,v) - d[v]
                cr = d[u] + cost - d[v]
                if dist_red[u] + cr < dist_red[v]:
                    dist_red[v]   = dist_red[u] + cr
                    parent_arc[v] = arc_idx
                    heapq.heappush(heap, (dist_red[v], v))

        if dist_red[t] == INF:
            return None, None
        return dist_red, parent_arc

    # ------------------------------------------------------------------
    # Augment along a path
    # ------------------------------------------------------------------

    def _augment(self, s: int, t: int, parent_arc: list):
        # Bottleneck
        bottleneck = float('inf')
        v = t
        while v != s:
            arc_idx    = parent_arc[v]
            bottleneck = min(bottleneck, self.edges[arc_idx][1])
            v          = self.edges[self.edges[arc_idx][3]][0]

        # Update residual capacities and cost
        path_cost = 0
        v = t
        while v != s:
            arc_idx = parent_arc[v]
            rev_idx = self.edges[arc_idx][3]
            self.edges[arc_idx][1] -= bottleneck
            self.edges[rev_idx][1] += bottleneck
            path_cost += self.edges[arc_idx][2] * bottleneck
            v = self.edges[rev_idx][0]

        return bottleneck, path_cost

    # ------------------------------------------------------------------
    # Solvers
    # ------------------------------------------------------------------

    def solve_mc(self, s: int, t: int, max_supply: int = None):
        self._check_no_negative_cycle()
        total_flow = 0
        total_cost = 0
        remaining  = max_supply if max_supply is not None else float('inf')

        while remaining > 0:
            dist, parent_arc = self._bellman_ford(s, t)
            if dist is None:
                break

            flow, cost  = self._augment(s, t, parent_arc)
            flow         = min(flow, remaining)
            total_flow  += flow
            total_cost  += cost
            remaining   -= flow

        arc_flows = {i: self.edges[i + 1][1] for i in range(0, len(self.edges), 2)}
        return total_flow, total_cost, arc_flows

    def solve_mcd(self, s: int, t: int, max_supply: int = None):
        self._check_no_negative_cycle()
        INF = float('inf')
        d    = [INF] * self.n
        d[s] = 0
        for _ in range(self.n - 1):
            updated = False
            for u in range(self.n):
                if d[u] == INF:
                    continue
                for arc_idx in self.graph[u]:
                    v, cap, cost, _ = self.edges[arc_idx]
                    if cap > 0 and d[u] + cost < d[v]:
                        d[v]    = d[u] + cost
                        updated = True
            if not updated:
                break

        d = [0 if x == INF else x for x in d]

        total_flow = 0
        total_cost = 0
        remaining  = max_supply if max_supply is not None else float('inf')

        while remaining > 0:
            dist_red, parent_arc = self._dijkstra(s, t, d)
            if dist_red is None:
                break

            # Update d[v] += dist_red[v]
            for v in range(self.n):
                if dist_red[v] < INF:
                    d[v] += dist_red[v]

            flow, cost  = self._augment(s, t, parent_arc)
            flow         = min(flow, remaining)
            total_flow  += flow
            total_cost  += cost
            remaining   -= flow

        arc_flows = {i: self.edges[i + 1][1] for i in range(0, len(self.edges), 2)}
        return total_flow, total_cost, arc_flows


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def build_from_data(data: dict):
    n           = data["num_nodes"]
    source      = data["source"]
    sink        = data["sink"]
    start_nodes = data["start_nodes"]
    end_nodes   = data["end_nodes"]
    capacities  = data["capacities"]
    unit_costs  = data["unit_costs"]
    max_supply  = data.get("max_supply", None)

    g = MinCostGraph(n)
    for u, v, cap, cost in zip(start_nodes, end_nodes, capacities, unit_costs):
        g.add_arc(u, v, cap, cost)

    return g, source, sink, start_nodes, end_nodes, capacities, unit_costs


# ---------------------------------------------------------------------------
# Printer
# ---------------------------------------------------------------------------

def print_results(algo, total_flow, total_cost, arc_flows,
                  start_nodes, end_nodes, capacities, unit_costs):
    label = "Bellman-Ford" if algo == "mc" else "Dijkstra + reduced costs"
    print("=" * 56)
    print(f"  MIN COST FLOW  [{label}]")
    print(f"  Total flow : {total_flow}")
    print(f"  Total cost : {total_cost}")
    print("=" * 56)
    print("\nFlow on each arc  (u -> v : flow / cap  @  cost/unit)")
    print("-" * 56)
    for i, (u, v, cap, cost) in enumerate(
            zip(start_nodes, end_nodes, capacities, unit_costs)):
        arc_idx  = i * 2
        flow     = arc_flows.get(arc_idx, 0)
        arc_cost = flow * cost
        print(f"  Arc {i:2d}  {u}->{v}  {flow:3d}/{cap:3d}  @{cost:3d}  "
              f"subtotal={arc_cost:5d}")
    print("=" * 56)