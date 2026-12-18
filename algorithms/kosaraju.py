def kosaraju(graph):
    visited = set()
    order = []

    def visit(node):
        visited.add(node)
        for neighbor in graph.get(node, ()):
            if neighbor not in visited:
                visit(neighbor)
        order.append(node)

    for node in graph:
        if node not in visited:
            visit(node)

    reversed_graph = {node: [] for node in graph}
    for node, neighbors in graph.items():
        for neighbor in neighbors:
            reversed_graph.setdefault(neighbor, []).append(node)

    visited.clear()
    components = []

    def collect(node, component):
        visited.add(node)
        component.append(node)
        for neighbor in reversed_graph.get(node, ()):
            if neighbor not in visited:
                collect(neighbor, component)

    for node in reversed(order):
        if node not in visited:
            component = []
            collect(node, component)
            components.append(component)

    return components
