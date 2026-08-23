import random
from collections import deque
import heapq
import math

class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""
    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        return random.choice(self.actions_pool)


class SimpleReflexAgent:
    """
    Practical 1: Acts strictly on the current percept.
    Has no memory of past actions or states.
    """
    def sense_and_act(self, percept: dict) -> str:
        if percept.get('food_here'):
            return 'Eat'
        if percept.get('wall_ahead'):
            return random.choice(['Left', 'Right', 'Down', 'Up'])
        return 'Up'


class ModelBasedAgent:
    """
    Practical 2: Maintains internal state (memory) to avoid getting stuck 
    in infinite loops when facing the same percept multiple times.
    """
    def __init__(self):
        self.last_action = None

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('wall_ahead'):
            possible_actions = ['Left', 'Right', 'Down', 'Up']
            if self.last_action in possible_actions:
                possible_actions.remove(self.last_action)
            chosen_action = random.choice(possible_actions)
            self.last_action = chosen_action
            return chosen_action
        return 'Up'


class SearchAgent:
    """
    Practical 3 & 4: Uses offline planning (BFS, DFS, UCS, A*) to find 
    the optimal path to a goal while avoiding walls and toxic traps.
    """
    def __init__(self):
        self.plan = []
        self.active_algo = 'AStar'  # Can be switched to 'BFS', 'DFS', 'UCS', or 'AStar'

    def manhattan_distance(self, pos: tuple, goal: tuple) -> int:
        """
        Calculates the Manhattan distance between current position and goal.
        Formula: h(n) = |x1 - x2| + |y1 - y2|
        """
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def euclidean_distance(self, pos: tuple, goal: tuple) -> float:
        """
        Calculates the Euclidean (straight-line) distance between current position and goal.
        Formula: h(n) = sqrt((x1 - x2)^2 + (y1 - y2)^2)
        """
        return math.sqrt((pos[0] - goal[0]) ** 2 + (pos[1] - goal[1]) ** 2)

    def sense_and_act(self, percept: dict) -> str:
        """
        Formulates a plan using global state if empty, then executes actions sequentially.
        """
        if not self.plan:
            agent_pos = tuple(percept.get('agent_pos', (0, 0)))
            all_food = percept.get('all_food', [])
            walls = percept.get('walls', [])
            traps = percept.get('toxic_traps', [])
            grid_size = percept.get('grid_size', (10, 10))
            
            if not all_food:
                return 'Up'
                
            # Find closest food pellet using Manhattan distance
            closest_food = min(
                all_food, 
                key=lambda f: abs(f[0] - agent_pos[0]) + abs(f[1] - agent_pos[1])
            )
            
            # Execute the selected search algorithm (passing walls, grid_size, and traps)
            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(agent_pos, tuple(closest_food), walls, grid_size, traps)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(agent_pos, tuple(closest_food), walls, grid_size, traps)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(agent_pos, tuple(closest_food), walls, grid_size, traps)
            elif self.active_algo == 'AStar':
                self.plan = self.astar_search(agent_pos, tuple(closest_food), walls, grid_size, traps, heuristic_type='manhattan')
            else:
                self.plan = self.bfs_search(agent_pos, tuple(closest_food), walls, grid_size, traps)
                
            if not self.plan:
                return 'Up'
                
        if self.plan:
            return self.plan.pop(0)
            
        return 'Up'

    # Note the parameter order: walls, grid_size, traps (to match autograder positional args)
    def bfs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple = (10, 10), traps: list = []) -> list:
        """Breadth-First Search using a FIFO queue (deque)."""
        width, height = grid_size
        walls_set = set(walls)
        traps_set = set(traps)
        
        queue = deque([(start_pos, [])])
        reached = {start_pos}
        
        moves = {
            'Up': (0, 1),
            'Down': (0, -1),
            'Left': (-1, 0),
            'Right': (1, 0)
        }
        
        while queue:
            (x, y), path = queue.popleft()
            
            if (x, y) == goal_pos:
                return path
            
            for action_name, (dx, dy) in moves.items():
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)
                
                if 0 <= nx < width and 0 <= ny < height:
                    if next_pos not in walls_set and next_pos not in traps_set and next_pos not in reached:
                        reached.add(next_pos)
                        queue.append((next_pos, path + [action_name]))
                        
        return []

    def dfs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple = (10, 10), traps: list = []) -> list:
        """Depth-First Search using a LIFO stack (standard list pop)."""
        width, height = grid_size
        walls_set = set(walls)
        traps_set = set(traps)
        
        frontier = [(start_pos, [])]
        reached = {start_pos}
        
        moves = {
            'Up': (0, 1),
            'Down': (0, -1),
            'Left': (-1, 0),
            'Right': (1, 0)
        }
        
        while frontier:
            (x, y), path = frontier.pop()
            
            if (x, y) == goal_pos:
                return path
                
            for action_name, (dx, dy) in moves.items():
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)
                
                if 0 <= nx < width and 0 <= ny < height:
                    if next_pos not in walls_set and next_pos not in traps_set and next_pos not in reached:
                        reached.add(next_pos)
                        frontier.append((next_pos, path + [action_name]))
                        
        return []

    def ucs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple = (10, 10), traps: list = []) -> list:
        """Uniform-Cost Search using a Priority Queue (heapq) ordered by path cost g(n)."""
        width, height = grid_size
        walls_set = set(walls)
        traps_set = set(traps)
        
        frontier = [(0, start_pos, [])]
        reached = {start_pos}
        
        moves = {
            'Up': (0, 1),
            'Down': (0, -1),
            'Left': (-1, 0),
            'Right': (1, 0)
        }
        
        while frontier:
            cost, (x, y), path = heapq.heappop(frontier)
            
            if (x, y) == goal_pos:
                return path
                
            for action_name, (dx, dy) in moves.items():
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)
                
                if 0 <= nx < width and 0 <= ny < height:
                    if next_pos not in walls_set and next_pos not in traps_set and next_pos not in reached:
                        reached.add(next_pos)
                        new_cost = cost + 1
                        heapq.heappush(frontier, (new_cost, next_pos, path + [action_name]))

        return []

    def astar_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple = (10, 10), traps: list = [], heuristic_type: str = 'manhattan') -> list:
        """
        A* Search using a Priority Queue (heapq) ordered by evaluation function f(n) = g(n) + h(n).
        """
        width, height = grid_size
        walls_set = set(walls)
        traps_set = set(traps)
        
        if heuristic_type == 'euclidean':
            h_cost = self.euclidean_distance(start_pos, goal_pos)
        else:
            h_cost = self.manhattan_distance(start_pos, goal_pos)
            
        frontier = [(h_cost, 0, start_pos, [])]
        reached = set()
        
        moves = {
            'Up': (0, 1),
            'Down': (0, -1),
            'Left': (-1, 0),
            'Right': (1, 0)
        }
        
        while frontier:
            f, g, (x, y), path = heapq.heappop(frontier)
            
            if (x, y) == goal_pos:
                return path
                
            if (x, y) in reached:
                continue
                
            reached.add((x, y))
            
            for action_name, (dx, dy) in moves.items():
                nx, ny = x + dx, y + dy
                next_pos = (nx, ny)
                
                if 0 <= nx < width and 0 <= ny < height:
                    if next_pos not in walls_set and next_pos not in traps_set and next_pos not in reached:
                        g_new = g + 1
                        
                        if heuristic_type == 'euclidean':
                            h_new = self.euclidean_distance(next_pos, goal_pos)
                        else:
                            h_new = self.manhattan_distance(next_pos, goal_pos)
                            
                        f_new = g_new + h_new
                        heapq.heappush(frontier, (f_new, g_new, next_pos, path + [action_name]))
                        
        return []


if __name__ == "__main__":
    agent = SearchAgent()
    mock_start = (0, 0)
    mock_goal = (3, 4)
    
    m_dist = agent.manhattan_distance(mock_start, mock_goal)
    e_dist = agent.euclidean_distance(mock_start, mock_goal)
    
    print(f"Manhattan Distance: {m_dist} (Expected: 7)")
    print(f"Euclidean Distance: {e_dist} (Expected: 5.0)")