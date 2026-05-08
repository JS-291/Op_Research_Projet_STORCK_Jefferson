import sys


USAGE = (
    "Usage: python main.py <problem_type> <input_file.txt>\n"
    "  problem_type : -mf | -mc | -mcd\n"
    "  input_file   : path to a .txt problem file"
)

def load_txt(path: str) -> dict: #txt parser
    try:
        with open(path) as f:
            lines = [ln.strip() for ln in f if ln.strip()]
    except FileNotFoundError:
        sys.exit(f"[ERROR] File not found: {path}")

    if not lines:
        sys.exit(f"[ERROR] Empty file: {path}")

    header = lines[0].split()
    if len(header) < 4:
        sys.exit(
            f"[ERROR] First line must be: num_nodes num_arcs source sink\n"
        )
    num_nodes, num_arcs, source, sink = int(header[0]), int(header[1]), int(header[2]), int(header[3])

    start_nodes, end_nodes, capacities, unit_costs = [], [], [], []
    for i, line in enumerate(lines[1:], start=2):
        parts = line.split()
        if len(parts) < 4:
            sys.exit(
                f"[ERROR] Line {i}: expected 'u v capacity unit_cost'"
            )
        start_nodes.append(int(parts[0]))
        end_nodes.append(int(parts[1]))
        capacities.append(int(parts[2]))
        unit_costs.append(int(parts[3]))

    if len(start_nodes) != num_arcs:
        print(
            f"[WARNING] Header says {num_arcs} arcs but found {len(start_nodes)}. "
            "Continuing with actual count."
        )

    return {
        "num_nodes":   num_nodes,
        "source":      source,
        "sink":        sink,
        "start_nodes": start_nodes,
        "end_nodes":   end_nodes,
        "capacities":  capacities,
        "unit_costs":  unit_costs,
    }


# ---------------------------------------------------------------------------
# Runners
# ---------------------------------------------------------------------------

def run_mf(data: dict):
    from max_flow import build_from_data, print_results
    g, source, sink, start_nodes, end_nodes, capacities = build_from_data(data)
    total_flow, arc_flows, min_cut = g.solve(source, sink)
    print_results(total_flow, arc_flows, min_cut, start_nodes, end_nodes, capacities)


def run_mc(data: dict, algo: str):
    from min_cost import build_from_data, print_results
    g, source, sink, start_nodes, end_nodes, capacities, unit_costs = build_from_data(data)

    try:
        solver = g.solve_mc if algo == "mc" else g.solve_mcd
        total_flow, total_cost, arc_flows = solver(source, sink)
    except ValueError as e:
        sys.exit(f"[ERROR] {e}")

    print_results(algo, total_flow, total_cost, arc_flows,
                  start_nodes, end_nodes, capacities, unit_costs)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) != 3:
        sys.exit(USAGE)

    problem_type = sys.argv[1].lower()
    input_path   = sys.argv[2]

    if problem_type not in ("-mf", "-mc", "-mcd"):
        sys.exit(f"[ERROR] Unknown problem type '{problem_type}'\n{USAGE}")

    data = load_txt(input_path)

    if problem_type == "-mf":
        run_mf(data)
    else:
        run_mc(data, problem_type.lstrip("-"))


if __name__ == "__main__":
    main()