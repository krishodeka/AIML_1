import time
import logging  # For proof-of-concept log

class DeliveryAgent:
    def __init__(self, env, planner='astar'):
        self.env = env
        self.planner = planner
        self.path = None
        self.current_state = env.start
        logging.basicConfig(filename='replan_log.txt', level=logging.INFO)
    
    def plan(self):
        if self.planner == 'bfs':
            self.path = bfs(self.env, self.current_state, self.env.goal)
        elif self.planner == 'ucs':
            self.path = ucs(self.env, self.current_state, self.env.goal)
        elif self.planner == 'astar':
            self.path, _, _ = astar(self.env, self.current_state, self.env.goal)
        else:  # sa
            self.path, _ = simulated_annealing(self.env, self.current_state, self.env.goal)
        return self.path
    
    def simulate_step(self):
        if not self.path or len(self.path) < 2:
            return False  # Done or failed
        
        next_state = self.path[1]
        t = self.current_state[2]
        
        # Check collision at next (dynamic may have moved)
        if not self.env.is_valid(next_state[0], next_state[1], t + 1):
            logging.info(f"t={t}: Collision detected at {next_state[:2]}. Replanning with {self.planner}.")
            if self.planner == 'sa':  # Local replan
                self.path, _ = simulated_annealing(self.env, self.current_state, self.env.goal)
            else:  # Full replan for others
                self.path = self.plan()[0] if self.planner != 'sa' else self.path
            if len(self.path) < 2:
                return False
            next_state = self.path[1]
        
        # Move
        self.current_state = next_state
        self.path = self.path[1:]  # Advance path
        return self.current_state[:2] != self.env.goal  # Continue?
    
    def run_simulation(self, max_steps=200):
        self.plan()
        steps = 0
        positions = [self.current_state[:2]]
        while self.simulate_step() and steps < max_steps:
            positions.append(self.current_state[:2])
            steps += 1
        cost = self.env.path_cost([self.env.start] + [p + (0,0) for p in positions])  # Approx
        return positions, cost, steps  # For viz/logging