import argparse
import matplotlib.pyplot as plt
from grid_env import GridEnv
from agent import DeliveryAgent
from planners import astar  # Import others as needed
import time

def visualize_path(env, path, map_file):
    plt.imshow(env.grid, cmap='Greens', origin='upper')  # Green=passable
    if path:
        xs, ys = zip(*[(s[0], s[1]) for s in path])
        plt.plot(ys, xs, 'r-', linewidth=2)  # Path
        plt.plot(ys[0], xs[0], 'go', label='Start')  # Mark S/G
        plt.plot(ys[-1], xs[-1], 'ro', label='Goal')
    plt.savefig(f'results/path_{map_file}.png')
    plt.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Autonomous Delivery Agent")
    parser.add_argument('--planner', choices=['bfs', 'ucs', 'astar', 'sa'], required=True)
    parser.add_argument('--map', required=True)
    parser.add_argument('--dynamic', action='store_true', help="Enable simulation with replan")
    args = parser.parse_args()
    
    env = GridEnv(args.map)
    agent = DeliveryAgent(env, args.planner)
    
    start_time = time.perf_counter()
    if args.dynamic:
        positions, cost, steps = agent.run_simulation()
        nodes = 0  # For SA, N/A; track in astar if hybrid
    else:
        if args.planner == 'astar':
            path, cost, nodes = astar(env, env.start, env.goal)
        else:
            path = agent.plan()  # Others return path only
            cost = env.path_cost(path)
            nodes = 0  # Implement counter if needed
        positions = [s[:2] for s in path] if path else []
        steps = len(path) - 1
    
    runtime = time.perf_counter() - start_time
    
    print(f"Planner: {args.planner}, Map: {args.map}")
    print(f"Path cost: {cost}, Steps: {steps}, Nodes expanded: {nodes}, Time: {runtime:.4f}s")
    