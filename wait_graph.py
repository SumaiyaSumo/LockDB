"""Return the first directed cycle reachable from a new waiter."""


def find_cycle(edges, root):
    visited = set()
    path = []

    def visit(node):
        if node in path:
            return path[path.index(node):]
        if node in visited:
            return []
        visited.add(node)
        path.append(node)
        for blocker in sorted(edges.get(node, set())):
            result = visit(blocker)
            if result:
                return result
        path.pop()
        return []

    return visit(root)
