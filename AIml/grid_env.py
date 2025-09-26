import numpy as np
import re  # For parsing dynamics

class GridEnv:
    def __init__(self, map_file):
        with open(map_file, 'r') as f:
            lines = f.readlines()
        dims = list(map(int, lines[0].split()))
        self.rows, self.cols = dims[0], dims[1]
        self.grid = np.zeros((self.rows, self.cols), dtype=int)
        line_idx = 1
        for i in range(self.rows):
            row = list(map(int, re.findall(r'[-+]?\d+', lines[line_idx])))  # Parse numbers
            self.grid[i] = row[:self.cols]  # Truncate if needed
            line_idx += 1
        
        # Find start and goal (assume S=0 at start, G=0 at goal; adjust grid to 1 after)
        self.start = None
        self.goal = None
        for i in range(self.rows):
            for j in range(self.cols):
                if self.grid[i, j] == 0:  # Placeholder for S/G
                    if self.start is None:
                        self.start = (i, j, 0, 100)  # (x,y,t,fuel); init fuel=100
                        self.grid[i, j] = 1
                    else:
                        self.goal = (i, j)
        
        # Parse dynamics (simple regex; extend for more obs)
        self.dynamics = {}
        if line_idx < len(lines):
            dyn_line = lines[line_idx].strip()
            if 'dynamic' in dyn_line:
                # Parse e.g., "obs1 (0 2 3)(1 3 3)"
                parts = re.findall(r'(\w+)\s+\$([^)]+)\$', dyn_line)
                for obs, times in parts:
                    self.dynamics[obs] = {}
                    time_pos = re.findall(r'(\d+)\s+(\d+)\s+(\d+)', times)
                    for t, x, y in time_pos:
                        self.dynamics[obs][int(t)] = (int(x), int(y))
        
        self.max_time = 200  # Constraint: prune if t > max_time
    
    def is_valid(self, x, y, t):
        if not (0 <= x < self.rows and 0 <= y < self.cols):
            return False
        cost = self.grid[x, y]
        if cost < 1:  # Static obstacle
            return False
        # Check dynamic at t (assume obstacles occupy at exact t)
        for obs in self.dynamics:
            if t in self.dynamics[obs] and self.dynamics[obs][t] == (x, y):
                return False
        return True
    
    def successors(self, state):
        x, y, t, fuel = state
        if t > self.max_time or fuel < 0:
            return []
        actions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 4-connected
        next_states = []
        for dx, dy in actions:
            nx, ny = x + dx, y + dy
            if self.is_valid(nx, ny, t + 1):
                move_cost = self.grid[nx, ny]
                if fuel >= move_cost:
                    next_states.append((nx, ny, t + 1, fuel - move_cost))
        return next_states
    
    def path_cost(self, path):
        if not path:
            return float('inf')
        total = 0
        for i in range(len(path) - 1):
            cost = self.grid[path[i+1][0], path[i+1][1]]
            total += cost  # +1 for time if needed (lambda=1)
        return total