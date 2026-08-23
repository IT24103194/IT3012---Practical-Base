import random
from collections import deque
import heapq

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
    Practical 3: Uses offline planning (BFS, DFS, UCS) to find 
    the optimal path to a goal before taking any actions.
    """
    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'  # Can be switched to 'DFS' or 'UCS'

    def sense_and_act(self, percept: dict) -> str:
        """
        Formulates a plan using global state if empty, then executes actions sequentially.
        """
        if not self.plan:
            agent_pos = tuple(percept.get('agent_pos', (0, 0)))
            all_food = percept.get('all_food', [])
            
            # --- START UPDATE ---
            # Grab both walls and traps from the percept
            walls = percept.get('walls', [])
            traps = percept.get('toxic_traps', [])
            
            # Combine them into a single list of obstacles to pass to the search algorithms
            combined_obstacles = walls + traps
            # --- END UPDATE ---
            
            grid_size = percept.get('grid_size', (10, 10))
            
            if not all_food:
                return 'Up'
                
            # Find closest food pellet using Manhattan distance
            closest_food = min(
                all_food, 
                key=lambda f: abs(f[0] - agent_pos[0]) + abs(f[1] - agent_pos[1])
            )
            
            # Execute the selected search algorithm using combined_obstacles instead of just walls
            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(agent_pos, tuple(closest_food), combined_obstacles, grid_size)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(agent_pos, tuple(closest_food), combined_obstacles, grid_size)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(agent_pos, tuple(closest_food), combined_obstacles, grid_size)
            else:
                self.plan = self.bfs_search(agent_pos, tuple(closest_food), combined_obstacles, grid_size)
                
            if not self.plan:
                return 'Up'
                
        if self.plan:
            return self.plan.pop(0)
            
        return 'Up'

    def bfs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple) -> list:
        """Breadth-First Search using a FIFO queue (deque)."""
        width, height = grid_size
        walls_set = set(walls)
        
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
                    if next_pos not in walls_set and next_pos not in reached:
                        reached.add(next_pos)
                        queue.append((next_pos, path + [action_name]))
                        
        return []

    def dfs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple) -> list:
        """Depth-First Search using a LIFO stack (standard list pop)."""
        width, height = grid_size
        walls_set = set(walls)
        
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
                    if next_pos not in walls_set and next_pos not in reached:
                        reached.add(next_pos)
                        frontier.append((next_pos, path + [action_name]))
                        
        return []

    def ucs_search(self, start_pos: tuple, goal_pos: tuple, walls: list, grid_size: tuple) -> list:
        """Uniform-Cost Search using a Priority Queue (heapq) ordered by path cost g(n)."""
        width, height = grid_size
        walls_set = set(walls)
        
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
                    if next_pos not in walls_set and next_pos not in reached:
                        reached.add(next_pos)
                        new_cost = cost + 1
                        heapq.heappush(frontier, (new_cost, next_pos, path + [action_name]))
                        
        return []