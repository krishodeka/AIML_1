import numpy as np
import os
import re  # Not used here, but for reference if extending

# Seed for reproducibility (same maps every run)
np.random.seed(42)

def generate_grid(rows, cols, obstacle_density=0.2, terrain_variation=True):
    """
    Generate a grid map:
    - Base: Costs 1-5 if terrain_variation=True (prob: 70% 1, 15% 2, 5% each 3-5).
    - Static obstacles: -1 with given density.
    - Start (0): Bottom-left half of bottom row (avoid obstacles).
    - Goal (0): Bottom-right half of bottom row (avoid obstacles).
    Returns: NumPy array (rows x cols) with integers.
    """
    # Base terrain costs
    grid = np.ones((rows, cols), dtype=int)  # Default 1
    if terrain_variation:
        terrain_probs = [1, 2, 3, 4, 5]
        terrain_p = [0.7, 0.15, 0.05, 0.05, 0.05]  # Mostly easy terrain
        terrain_map = np.random.choice(terrain_probs, size=(rows, cols), p=terrain_p)
        grid = terrain_map
    
    # Add static obstacles randomly
    obs_mask = np.random.random((rows, cols)) < obstacle_density
    grid[obs_mask] = -1
    
    # Place Start: Bottom row, left half (cols//2 candidates)
    start_candidates = [(rows-1, j) for j in range(cols//2)]
    np.random.shuffle(start_candidates)  # Seeded random order
    start_pos = next((pos for pos in start_candidates if grid[pos[0], pos[1]] != -1), (rows-1, 0))
    grid[start_pos] = 0  # Mark Start as 0
    
    # Place Goal: Bottom row, right half
    goal_candidates = [(rows-1, j) for j in range(cols//2, cols)]
    np.random.shuffle(goal_candidates)
    goal_pos = next((pos for pos in goal_candidates if grid[pos[0], pos[1]] != -1), (rows-1, cols-1))
    grid[goal_pos] = 0  # Mark Goal as 0
    
    return grid, start_pos, goal_pos

def save_map(grid, filename, dynamics=None):
    """
    Save grid to .txt file in expected format.
    - First line: rows cols
    - Grid: rows lines of space-separated ints
    - If dynamics: Last line 'dynamic obs1 (t x y)... obs2 ...'
    """
    os.makedirs('maps', exist_ok=True)
    filepath = f'maps/{filename}'
    with open(filepath, 'w') as f:
        f.write(f"{grid.shape[0]} {grid.shape[1]}\n")
        for row in grid:
            f.write(' '.join(map(str, row)) + '\n')
        if dynamics:
            # Format: 'dynamic ' + joined strings for each obstacle
            dyn_str = 'dynamic ' + ' '.join(dynamics)
            f.write(dyn_str + '\n')
    print(f"Generated {filepath}")
    print(f"  - Shape: {grid.shape}")
    print(f"  - Start: {start_pos}")  # These are captured from generate_grid
    print(f"  - Goal: {goal_pos}")
    if dynamics:
        print(f"  - Dynamics: {len(dynamics)} obstacles")

# Generate and save all maps
# Small: 10x10, low obstacles
small_grid, start_pos, goal_pos = generate_grid(10, 10, obstacle_density=0.1, terrain_variation=True)
save_map(small_grid, 'small_grid.txt')

# Medium: 20x20, medium obstacles/terrain
medium_grid, start_pos, goal_pos = generate_grid(20, 20, obstacle_density=0.15, terrain_variation=True)
save_map(medium_grid, 'medium_grid.txt')

# Large: 50x50, high density for scalability test
large_grid, start_pos, goal_pos = generate_grid(50, 50, obstacle_density=0.25, terrain_variation=True)
save_map(large_grid, 'large_grid.txt')

# Dynamic: 15x15 base + 2 moving obstacles (patrol patterns to trigger replan)
dynamic_grid, start_pos, goal_pos = generate_grid(15, 15, obstacle_density=0.1, terrain_variation=True)
dynamics = [
    'obs1 (0 5 5)(1 5 6)(2 5 7)(3 5 8)(4 5 7)(5 5 6)',  # Horizontal patrol, blocks ~t=3
    'obs2 (0 10 10)(1 9 10)(2 8 10)(3 7 10)(4 8 10)(5 9 10)'  # Vertical patrol
]
save_map(dynamic_grid, 'dynamic_grid.txt', dynamics=dynamics)

print("\nAll maps generated successfully!")
print("Next steps:")
print("- Install deps: pip install -r requirements.txt")
print("- Validate: python -c \"from grid_env import GridEnv; env = GridEnv('maps/small_grid.txt'); print('Success:', env.grid.shape)\"")
print("- Run example: python main.py --planner astar --map maps/small_grid.txt")
print("- For dynamic demo: python main.py --planner sa --map maps/dynamic_grid.txt --dynamic")
print("- Check replan_log.txt for proof-of-concept replanning.")