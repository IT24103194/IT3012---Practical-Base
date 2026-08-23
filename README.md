# IT3012 - Intelligent Agents: Practicals 01, 02, 03 & 04

This repository contains the completed implementation for the IT3012 Intelligent Agents assignment. The project simulates a grid environment where an agent must navigate a board to collect food while avoiding hazards, toxic traps, and moving opponents, transitioning from simple reactive behaviors to complex offline planning.

## 🚀 Features Implemented

### 1. Agent Architectures (`agent.py`)
* **Simple Reflex Agent (Practical 1):** Reacts purely to immediate sensory percepts using strict Condition-Action (IF-THEN) rules without any memory of past states. (Note: Prone to infinite loops under partial observability).
* **Model-Based Agent (Practical 2):** Maintains an internal state (memory) using a `last_action` tracker. By utilizing a basic Transition Model, it successfully breaks out of infinite loops when trapped in corners.
* **Search Agent (Practicals 3 & 4):** A Goal-Based planning agent that uses a global world model to formulate complete offline plans before taking a physical step. It successfully routes around both walls and toxic traps using four classical algorithms:
  * **Breadth-First Search (BFS):** Uses a FIFO queue to explore the shallowest nodes first, generating the optimal, most direct path.
  * **Depth-First Search (DFS):** Uses a LIFO stack to dive deep into single paths, resulting in erratic, winding, but safe routes.
  * **Uniform-Cost Search (UCS):** Uses a Priority Queue ordered by path cost ($g(n)$). Yields the optimal path (identical to BFS in this uniform-cost grid).
  * **A* Search (AStar):** An informed search algorithm that uses a Priority Queue ordered by an evaluation function $f(n) = g(n) + h(n)$. By employing Manhattan or Euclidean distance heuristics, it dramatically reduces the number of explored nodes while still guaranteeing an optimal path.

### 2. Environment Modifications (`visual_grid_game.py`)
* **Partial Observability Constraints:** The environment limits Reflex agents to local Boolean sensors (`wall_ahead`, `toxin_here`) rather than global map knowledge.
* **Global World Model:** Exposes `grid_size`, `walls`, and `toxic_traps` for the Search Agent to simulate paths offline.
* **Toxic Traps (New Hazard):** Added hidden toxic traps to the environment to enforce hazard evasion. 
* **Visual Rendering:** Scalable Tkinter GUI where traps are rendered as custom purple triangles, walls as gray blocks, and opponents as moving red squares.

---

## 📂 File Structure
* `agent.py`: Contains the logic, internal states, and decision-making algorithms for the different agent architectures.
* `visual_grid_game.py`: Contains the environment logic (`VisualGridHuntGame`) and the visual Tkinter wrapper (`GridGameGUI`).
* `test_agents.py`: The autograder unit tests to verify agent functionality and offline pathfinding.

---

## 🛠️ How to Run & Test

### 1. Running the Agent Autograder (Unit Tests)
To verify that the foundational logic and memory structures for the agents are functioning correctly, run the test suite from your terminal:

```bash
python test_agents.py
```

### 2. Running the Visual Grid Simulation
To watch the agents navigate the environment in real-time, run the main GUI file:

```bash
python visual_grid_game.py
```

#### How to Switch Search Algorithms (BFS, DFS, UCS, AStar)
You can easily swap the active pathfinding algorithm to observe the difference between optimal paths (BFS/UCS), winding paths (DFS), and highly efficient heuristic-driven paths (AStar).

1. Open `visual_grid_game.py`.
2. Scroll to the bottom of the file to the `run_loop(self)` method inside the `GridGameGUI` class.
3. Change the `agent.active_algo` string to your desired algorithm:

```python
    def run_loop(self):
        self.btn.config(state="disabled")

        # Instantiate the SearchAgent and configure the desired search strategy
        agent = SearchAgent()

        # Change this string to 'BFS', 'DFS', 'UCS', or 'AStar'
        agent.active_algo = 'AStar' 
```
4. Save the file and restart the simulation.