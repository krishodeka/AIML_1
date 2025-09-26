# CSA2001 Project 1: Autonomous Delivery Agent

## Dependencies
pip install -r requirements.txt  # numpy, matplotlib, heapq (standard)

## Running
- Load a map: python main.py --planner astar --map small_grid.txt
- Planners: bfs, ucs, astar, sa (simulated annealing for replanning)
- For dynamics: Maps with dynamic sections will trigger replanning.
- Tests: pytest test_env.py  # Run unit tests

## Maps Included
- small_grid.txt: 10x10 static
- medium_grid.txt: 20x20 with terrain
- large_grid.txt: 50x50 complex
- dynamic_grid.txt: 15x15 with moving obstacles

## Reproducibility
- Python 3.10+, seeded random (np.random.seed(42))
- Hardware: [Your CPU/RAM, e.g., Intel i7, 16GB]