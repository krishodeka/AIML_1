import subprocess
import os
import re
from statistics import mean, stdev
import sys

# Configuration
num_runs = 5  # Number of runs per planner/map combo (for avg/std)
static_maps = ['small_grid.txt', 'medium_grid.txt', 'large_grid.txt']
static_planners = ['bfs', 'ucs', 'astar']
dynamic_map = 'dynamic_grid.txt'
dynamic_planner = 'sa'  # SA for local replanning; change to 'astar' for full replan comparison

def parse_metrics(output):
    """
    Parse main.py output to extract metrics.
    Assumes format: "Path cost: X, Steps: Y, Nodes expanded: Z, Time: W"
    Returns dict: {'cost': float, 'steps': int, 'nodes': int, 'time': float}
    Handles 'inf' or errors.
    """
    metrics = {'cost': [], 'steps': [], 'nodes': [], 'time': []}
    lines = output.strip().split('\n')
    for line in lines:
        if 'Path cost:' in line:
            # Extract e.g., "Path cost: 28, Steps: 18, Nodes expanded: 120, Time: 0.0123s"
            match = re.search(r'Path cost:\s*([\d.]+|inf),\s*Steps:\s*(\d+),\s*Nodes expanded:\s*(\d+|N/A),\s*Time:\s*([\d.]+)s', line)
            if match:
                cost = float(match.group(1)) if match.group(1) != 'inf' else float('inf')
                steps = int(match.group(2))
                nodes = int(match.group(3)) if match.group(3) != 'N/A' else 0  # SA has N/A
                time = float(match.group(4))
                metrics['cost'].append(cost)
                metrics['steps'].append(steps)
                metrics['nodes'].append(nodes)
                metrics['time'].append(time)
    return metrics

def run_planner(planner, map_file, dynamic=False):
    """
    Run main.py once and return parsed metrics dict.
    """
    cmd = ['python', 'main.py', '--planner', planner, '--map', f'maps/{map_file}']
    if dynamic:
        cmd.append('--dynamic')
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)  # 60s timeout for large
        if result.returncode != 0:
            print(f"Error running {planner} on {map_file}: {result.stderr}")
            return {'cost': [float('inf')], 'steps': [0], 'nodes': [0], 'time': [0]}
        
        stdout = result.stdout
        print(f"Raw output: {stdout.strip()[:100]}...")  # Truncate for console
        return parse_metrics(stdout)
    except subprocess.TimeoutExpired:
        print(f"Timeout for {planner} on {map_file}")
        return {'cost': [float('inf')], 'steps': [0], 'nodes': [0], 'time': [0]}

def compute_summary(metrics):
    """
    Compute averages and std devs from list of metrics.
    Returns dict with 'avg_cost', 'std_cost', etc.
    """
    if not metrics['cost']:  # Empty
        return {'avg_cost': float('inf'), 'std_cost': 0, 'avg_steps': 0, 'std_steps': 0,
                'avg_nodes': 0, 'std_nodes': 0, 'avg_time': 0, 'std_time': 0}
    
    def safe_mean(lst):
        return mean([x for x in lst if x != float('inf')]) if lst else float('inf')
    
    def safe_stdev(lst):
        finite = [x for x in lst if x != float('inf')]
        return stdev(finite) if len(finite) > 1 else 0
    
    return {
        'avg_cost': safe_mean(metrics['cost']),
        'std_cost': safe_stdev(metrics['cost']),
        'avg_steps': safe_mean(metrics['steps']),
        'std_steps': safe_stdev(metrics['steps']),
        'avg_nodes': safe_mean(metrics['nodes']),
        'std_nodes': safe_stdev(metrics['nodes']),
        'avg_time': safe_mean(metrics['time']),
        'std_time': safe_stdev(metrics['time'])
    }

def log_to_file(content, filename='results/experiment_log.txt'):
    """
    Append content to log file.
    """
    os.makedirs('results', exist_ok=True)
    with open(filename, 'a') as f:
        f.write(content + '\n' + '='*50 + '\n')

# Main execution
print("Running experiments...")
os.makedirs('results', exist_ok=True)
log_to_file("=== CSA2001 Project 1 Experiments Log ===")
log_to_file(f"Date: {os.popen('date').read().strip() if os.name != 'nt' else 'Windows'}")
log_to_file(f"Num runs per combo: {num_runs}\n")

# Static maps experiments
print("--- Static Maps (BFS, UCS, A*) ---")
for map_file in static_maps:
    for planner in static_planners:
        print(f"\nRunning {planner} on {map_file} ({num_runs} runs)...")
        all_metrics = {'cost': [], 'steps': [], 'nodes': [], 'time': []}
        
        for run_num in range(1, num_runs + 1):
            metrics = run_planner(planner, map_file, dynamic=False)
            # Accumulate
            all_metrics['cost'].extend(metrics['cost'])
            all_metrics['steps'].extend(metrics['steps'])
            all_metrics['nodes'].extend(metrics['nodes'])
            all_metrics['time'].extend(metrics['time'])
            # Log raw
            log_content = f"Run {run_num} - {planner} on {map_file}:\n{metrics}"
            print(log_content)
            log_to_file(log_content)
        
        # Summary
        summary = compute_summary({'cost': all_metrics['cost'], 'steps': all_metrics['steps'],
                                   'nodes': all_metrics['nodes'], 'time': all_metrics['time']})
        print(f"Summary for {planner} on {map_file}: "
              f"Avg Cost: {summary['avg_cost']:.1f} ± {summary['std_cost']:.1f}, "
              f"Avg Steps: {summary['avg_steps']:.1f} ± {summary['std_steps']:.1f}, "
              f"Avg Nodes: {summary['avg_nodes']:.1f} ± {summary['std_nodes']:.1f}, "
              f"Avg Time: {summary['avg_time']:.4f}s ± {summary['std_time']:.4f}s")
        
        log_to_file(f"Summary - {planner} on {map_file}: {summary}")

# Dynamic map experiments (SA with replanning)
print("\n--- Dynamic Map (SA with --dynamic) ---")
print(f"Running {dynamic_planner} on {dynamic_map} ({num_runs} runs)...")
all_metrics = {'cost': [], 'steps': [], 'nodes': [], 'time': []}

for run_num in range(1, num_runs + 1):
    metrics = run_planner(dynamic_planner, dynamic_map, dynamic=True)
    all_metrics['cost'].extend(metrics['cost'])
    all_metrics['steps'].extend(metrics['steps'])
    all_metrics['nodes'].extend(metrics['nodes'])
    all_metrics['time'].extend(metrics['time'])
    log_content = f"Run {run_num} - {dynamic_planner} on {dynamic_map} (dynamic): {metrics}"
    print(log_content)
    log_to_file(log_content)

summary = compute_summary({'cost': all_metrics['cost'], 'steps': all_metrics['steps'],
                           'nodes': all_metrics['nodes'], 'time': all_metrics['time']})
print(f"Summary for {dynamic_planner} on {dynamic_map}: "
      f"Avg Cost: {summary['avg_cost']:.1f} ± {summary['std_cost']:.1f}, "
      f"Avg Steps: {summary['avg_steps']:.1f} ± {summary['std_steps']:.1f}, "
      f"Avg Nodes: {summary['avg_nodes']:.1f} ± {summary['std_nodes']:.1f}, "
      f"Avg Time: {summary['avg_time']:.4f}s ± {summary['std_time']:.4f}s")
log_to_file(f"Summary - {dynamic_planner} on {dynamic_map}: {summary}")

print(f"\nAll experiments complete! Check results/experiment_log.txt for full logs.")
print("For report: Use summaries for tables (e.g., A* efficient on large).")
print("Dynamic: Review replan_log.txt for collision/replan proof.")