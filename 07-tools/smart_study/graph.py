"""Generic prerequisite-graph validation and topological ordering."""


def prerequisite_order(nodes, edges):
    """Return a deterministic prerequisite-first order or reject invalid graphs.

    Each edge is a pair (prerequisite, dependent). No graph is persisted.
    """
    if not isinstance(nodes, (list, tuple)):
        raise TypeError("nodes must be a list or tuple")
    if not isinstance(edges, (list, tuple)):
        raise TypeError("edges must be a list or tuple")
    if any(not isinstance(node, str) or not node for node in nodes):
        raise ValueError("node identifiers must be non-empty strings")
    if len(set(nodes)) != len(nodes):
        raise ValueError("node identifiers must be unique")

    known = set(nodes)
    outgoing = {node: set() for node in nodes}
    indegree = {node: 0 for node in nodes}
    for edge in edges:
        if not isinstance(edge, (list, tuple)) or len(edge) != 2:
            raise ValueError("each edge must contain prerequisite and dependent")
        prerequisite, dependent = edge
        if prerequisite not in known or dependent not in known:
            raise ValueError("edge references an unknown node")
        if dependent not in outgoing[prerequisite]:
            outgoing[prerequisite].add(dependent)
            indegree[dependent] += 1

    ready = sorted(node for node, degree in indegree.items() if degree == 0)
    order = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for dependent in sorted(outgoing[node]):
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                ready.append(dependent)
                ready.sort()

    if len(order) != len(nodes):
        raise ValueError("prerequisite graph contains a cycle")
    return order
