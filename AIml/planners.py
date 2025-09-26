import heapq
from math import inf
import random  # For SA

def heuristic(state, goal, env):
    """Admissible: Manhattan * min_cost=1 <= true cost"""
    x, y, _, _ = state
    gx, gy = goal
    return abs(x - gx) + abs(y - gy)

def bfs(env, start, goal):
    """Uninformed: Shortest path in steps (ignores terrain cost)"""
    from collections import deque
    queue = deque([start])
    came_from = {start: None}
    visited = set([start])
    
    while queue:
        current = queue.popleft()
        if current[:2] == goal:
            return reconstruct_path(came_from, current)
        
        for next_state in env.successors(current):
            if next_state not in visited:
                visited.add(next_state)
                queue.append(next_state)
                came_from[next_state] = current
    return None

def ucs(env, start, goal):
    """Uninformed: Min cost (terrain-aware)"""
    open_set = [(0, start)]  # (g, state)
    came_from = {}
    g_score = {start: 0}
    
    while open_set:
        _, current = heapq.heappop(open_set)
        if current[:2] == goal:
            return reconstruct_path(came_from, current)
        
        for next_state in env.successors(current):
            move_cost = env.grid[next_state[0], next_state[1]]
            tentative_g = g_score[current] + move_cost
            if tentative_g < g_score.get(next_state, inf):
                came_from[next_state] = current
                g_score[next_state] = tentative_g
                # f = g (no h)
                heapq.heappush(open_set, (tentative_g, next_state))
    return None

def astar(env, start, goal):
    """Informed: A* with admissible heuristic"""
    open_set = [(heuristic(start, goal, env), 0, start)]  # (f, g, state)
    came_from = {}
    g_score = {start: 0}
    nodes_expanded = 0
    
    while open_set:
        _, g, current = heapq.heappop(open_set)
        nodes_expanded += 1
        if current[:2] == goal:
            path = reconstruct_path(came_from, current)
            return path, g, nodes_expanded
        
        for next_state in env.successors(current):
            move_cost = env.grid[next_state[0], next_state[1]]
            tentative_g = g_score[current] + move_cost
            if tentative_g < g_score.get(next_state, inf):
                came_from[next_state] = current
                g_score[next_state] = tentative_g
                f = tentative_g + heuristic(next_state, goal, env)
                heapq.heappush(open_set, (f, tentative_g, next_state))
    return None, inf, nodes_expanded

def reconstruct_path(came_from, current):
    path = []
    while current is not None:
        path.append(current)
        current = came_from.get(current)
    return path[::-1]  # Reverse to start->goal

def simulated_annealing(env, current_state, goal, horizon=10, init_temp=100, cooling=0.95, epochs=50):
    """Local search for replanning: SA over short horizon"""
    def evaluate_path(path, env, goal):
        cost = env.path_cost(path)
        # Penalty for collisions in simulation
        for i, state in enumerate(path):
            if not env.is_valid(state[0], state[1], state[2]):
                cost += 100  # High penalty
        # Incomplete path penalty
        if path[-1][:2] != goal:
            cost += heuristic(path[-1], goal, env) * 10
        return cost
    
    def perturb_path(path):
        if len(path) < 2:
            return path
        new_path = path.copy()
        idx = random.randint(0, len(new_path)-2)
        # Simple perturb: Swap next action or add random move
        dx, dy = random.choice([(-1,0),(1,0),(0,-1),(0,1)])
        nx, ny = new_path[idx+1][0] + dx, new_path[idx+1][1] + dy
        if env.is_valid(nx, ny, new_path[idx+1][2]):
            new_path[idx+1] = (nx, ny, new_path[idx+1][2], new_path[idx+1][3] - env.grid[nx, ny])
        return new_path[:horizon]  # Limit length
    
    # Init current path: Greedy forward from current_state
    current_path = [current_state]
    for _ in range(horizon - 1):
        succ = env.successors(current_path[-1])
        if succ:
            next_state = min(succ, key=lambda s: heuristic(s, goal, env))  # Greedy
            current_path.append(next_state)
        else:
            break
    
    best_path = current_path[:]
    best_cost = evaluate_path(best_path, env, goal)
    temp = init_temp
    
    for _ in range(epochs):
        neighbor = perturb_path(current_path)
        neighbor_cost = evaluate_path(neighbor, env, goal)
        delta = neighbor_cost - best_cost
        if delta < 0 or random.random() < np.exp(-delta / temp):
            current_path = neighbor
            if neighbor_cost < best_cost:
                best_cost = neighbor_cost
                best_path = neighbor
        temp *= cooling
    
    return best_path, best_cost  # For replanning