import re
import os
import matplotlib.pyplot as plt
import numpy as np

# Configuration
log_file = 'results/experiment_log.txt'
output_dir = 'results'
static_maps = ['small_grid.txt', 'medium_grid.txt', 'large_grid.txt']
static_planners = ['bfs', 'ucs', 'astar']
dynamic_map = 'dynamic_grid.txt'
dynamic_planner = 'sa'

def parse_log(log_file):
    """
    Parse experiment_log.txt for summaries.
    Returns dict: {'planner_map': {'avg_cost': X, 'std_cost': Y, 'avg_nodes': Z, ...}}
    """
    data = {}
    if not os.path.exists(log_file):
        print(f"Error: {log_file} not found. Run run_experiments.py first.")
        return data
    
    with open(log_file, 'r') as f:
        content = f.read()
    
    # Regex for summaries: "Summary - {planner} on {map}: {'avg_cost': 28.0, 'std_cost': 0.0, ...}"
    pattern = r"Summary - (\w+) on (\w+): \{('avg_cost': [\d.]+, 'std_cost': [\d.]+, 'avg_steps': [\d.]+, 'std_steps': [\d.]+, 'avg_nodes': [\d.]+, 'std_nodes': [\d.]+, 'avg_time': [\d.]+, 'std_time': [\d.]+)\}"
    matches = re.findall(pattern, content)
    
    for planner, map_file, metrics_str in matches:
        # Parse inner dict string (simplified; assumes exact keys/order)
        inner_pattern = r"'avg_cost': ([\d.]+), 'std_cost': ([\d.]+), 'avg_steps': ([\d.]+), 'std_steps': ([\d.]+), 'avg_nodes': ([\d.]+), 'std_nodes': ([\d.]+), 'avg_time': ([\d.]+), 'std_time': ([\d.]+)"
        inner_match = re.search(inner_pattern, metrics_str)
        if inner_match:
            key = f"{planner}_{map_file}"
            data[key] = {
                'avg_cost': float(inner_match.group(1)),
                'std_cost': float(inner_match.group(2)),
                'avg_nodes': float(inner_match.group(5)),
                'std_nodes': float(inner_match.group(6)),
                'avg_time': float(inner_match.group(7)),
                'std_time': float(inner_match.group(8))
            }
    
    # For dynamic: Assume single entry like 'sa_dynamic_grid.txt'
    dynamic_key = f"{dynamic_planner}_{dynamic_map}"
    if dynamic_key in data:
        print(f"Found dynamic data for {dynamic_key}")
    
    print(f"Parsing complete. Found {len(data)} entries.")
    return data

def create_plots(data):
    """
    Generate and save plots from parsed data.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Cost Comparison: Bar chart for static maps
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(static_maps))
    width = 0.25  # Bar width
    
    for i, planner in enumerate(static_planners):
        costs = [data.get(f"{planner}_{m}", {}).get('avg_cost', 0) for m in static_maps]
        errors = [data.get(f"{planner}_{m}", {}).get('std_cost', 0) for m in static_maps]
        ax.bar(x + i*width, costs, width, label=planner.upper(), yerr=errors, capsize=5)
    
    ax.set_xlabel('Map Size')
    ax.set_ylabel('Average Path Cost')
    ax.set_title('Path Cost Comparison Across Planners and Maps')
    ax.set_xticks(x + width)
    ax.set_xticklabels(['Small (10x10)', 'Medium (20x20)', 'Large (50x50)'])
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'{output_dir}/cost_comparison.png', dpi=300)
    plt.close()  # Or plt.show() to display
    print("Generated cost_comparison.png")
    
    # 2. Efficiency: Nodes Expanded
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, planner in enumerate(static_planners):
        nodes = [data.get(f"{planner}_{m}", {}).get('avg_nodes', 0) for m in static_maps]
        errors = [data.get(f"{planner}_{m}", {}).get('std_nodes', 0) for m in static_maps]
        ax.bar(x + i*width, nodes, width, label=planner.upper(), yerr=errors, capsize=5)
    
    ax.set_xlabel('Map Size')
    ax.set_ylabel('Average Nodes Expanded')
    ax.set_title('Search Efficiency: Nodes Expanded')
    ax.set_xticks(x + width)
    ax.set_xticklabels(['Small (10x10)', 'Medium (20x20)', 'Large (50x50)'])
    ax.legend()
    plt.yscale('log')  # Log scale for large differences
    plt.tight_layout()
    plt.savefig(f'{output_dir}/efficiency_comparison.png', dpi=300)
    plt.close()
    print("Generated efficiency_comparison.png")
    
    # 3. Time Comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, planner in enumerate(static_planners):
        times = [data.get(f"{planner}_{m}", {}).get('avg_time', 0) for m in static_maps]
        errors = [data.get(f"{planner}_{m}", {}).get('std_time', 0) for m in static_maps]
        ax.bar(x + i*width, times, width, label=planner.upper(), yerr=errors, capsize=5)
    
    ax.set_xlabel('Map Size')
    ax.set_ylabel('Average Runtime (seconds)')
    ax.set_title('Runtime Comparison Across Planners and Maps')
    ax.set_xticks(x + width)
    ax.set_xticklabels(['Small (10x10)', 'Medium (20x20)', 'Large (50x50)'])
    ax.legend()
    plt.tight_layout()
    plt.savefig(f'{output_dir}/time_comparison.png', dpi=300)
    plt.close()
    print("Generated time_comparison.png")
    
    # 4. Dynamic Summary: Simple line plot of costs over runs (placeholder; parse raw if needed)
    dynamic_key = f"{dynamic_planner}_{dynamic_map}"
    if dynamic_key in data:
        # For demo: Plot avg cost (extend to parse raw runs if log has them)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(['Dynamic (SA)'], [data[dynamic_key]['avg_cost']], yerr=[data[dynamic_key]['std_cost']], capsize=5)
        ax.set_ylabel('Average Path Cost')
        ax.set_title('SA on Dynamic Map (with Replanning)')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/dynamic_summary.png', dpi=300)
        plt.close()
        print("Generated dynamic_summary.png")

# Main execution
print("Parsing results/experiment_log.txt...")
data = parse_log(log_file)
if data:
    create_plots(data)
    print("All plots generated! Use in report.tex with \\includegraphics{results/cost_comparison.png}")
else:
    print("No data found. Run run_experiments.py first.")