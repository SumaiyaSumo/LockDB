def select_victim(cycle, held, retries, policy):
    if policy == "Newest":
        return max(cycle)

    # Prefer cheap rollbacks. Penalize repeated victimization.
    def cost(tid):
        return (len(held[tid]) + 4 * retries[tid], -tid)

    return min(cycle, key=cost)
