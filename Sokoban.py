"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""
from pysat.card import CardEnc
from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement




from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(grid)
        self.M = len(grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None

        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()
        
        self.num_boxes = len(self.boxes)
        self.cnf = CNF()

    def _parse_grid(self):
        """Parse grid to find player, boxes, and goals."""
        # TODO: Implement parsing logic
        c=0
        for i in range(self.N):
            for j in range(self.M):
                pcell=self.grid[i][j]
                if pcell=='P':
                    self.player_start=(i,j)
                    
                elif pcell=='B':
                    c=c+1
                    self.boxes.append((i,j))
                elif pcell=='G':
                    self.goals.append((i,j))
                
        
        pass

    def var_player(self, x, y, t):
    # Unique ID for player at (x,y) at time t
    # Grid: N×M, Time: T
        return 1+t*(self.N*self.M)+x*self.M + y

    def var_box(self, b, x, y, t):
    # Unique ID for box b at (x,y) at time t
    #Offset each box by max possible player variables to avoid collisions,so that box values are always greater than player values.No collisions
        max_player = (self.T+1)*(self.N*self.M)
        return 1+max_player+b*(self.N*self.M*(self.T+1))+t*(self.N*self.M)+x*self.M + y # Unique ID for box b at (x,y) at time t


    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        # TODO: Add constraints for:
        # 1. Initial conditions
        # 2. Player movement
        # 3. Box movement (push rules)
        # 4. Non-overlap constraints
        # 5. Goal conditions
        # 6. Other conditions
        lenbox=len(self.boxes)
        lengoal=len(self.goals)
        n=self.N
        m=self.M
        #initialisation-appending the initial values 
        bi=0
        for i in range(n):
            for j in range(m):
                if (self.grid[i][j]=="P"):
                    self.cnf.append([self.var_player(i,j,0)])
                elif (self.grid[i][j]=="B"):#If it's a box,then appending it to self.boxes

                        self.cnf.append([self.var_box(bi,i,j,0)])
                        bi=bi+1
                    
                elif self.grid[i][j] == "#":   # if there is a wall at that position ,we make sure that no box or player visit that box 
                    for t in range(self.T+1):     
                        self.cnf.append([-self.var_player(i, j, t)])
                        for ji in range(self.num_boxes):
                            self.cnf.append([-self.var_box(ji,i, j, t)])

        #for boxes movement
        # Box + Player movement constraints using temporary sets
        for t in range(self.T):
            for b in range(len(self.boxes)):
                for x in range(self.N):
                    for y in range(self.M):
                        if self.grid[x][y] == '#':
                             continue
                  
                        decell=[]# Temporary list to store all valid moves for this box at t
                        decell.append(-self.var_box(b,x,y,t))
                        for dx, dy in [(0,1),(0,-1),(1,0),(-1,0),(0,0)]:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.N and 0 <= ny < self.M and self.grid[nx][ny] != '#':
                                decell.append(self.var_box(b,nx,ny,t+1))
                        self.cnf.append(decell) #box can only movee either to neighbors or remain at the same position at t+1
                        #for player neighbors
                        becell=[] # Temporary list to store all valid moves for the player at t
                        becell.append(-self.var_player(x,y,t))
                        for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]: #only neighbors
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < self.N and 0 <= ny < self.M and self.grid[nx][ny] != '#':
                                becell.append(self.var_player(nx,ny,t+1)) #player is not allowed to stay in the same position until boxes reach goals
                        self.cnf.append(becell)
        
                        box_stay = self.var_box(b, x, y, t+1)
                        # if player is present at (x,y) at time t then the player should be at one of the positions in the neighbors

        # ---- Case 2: Box moves to neighbor,player movement accordingly
                        for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                            nx, ny = x + dx, y + dy  # new box position, should only be the neighbors
                            if 0 <= nx < self.N and 0 <= ny < self.M and self.grid[nx][ny] != '#': #should be in limits
                                new_box = self.var_box(b, nx, ny, t+1)
                                

            # player must be behind at time t if player moves to new position in its neighbor
                                px, py = x - dx, y - dy #these values are for the cell at the back
                                if 0 <= px < self.N and 0 <= py < self.M and self.grid[px][py] != '#':
                                    # player must be behind at time t if player moves to new position in its neighbor
                                    temp_clause = [-self.var_box(b,x,y,t),-new_box, self.var_player(px, py, t)]
                                    # player must be at the old box position at time t+1 if box moves to new position in its neighbor
                                    temp_ = [-self.var_box(b,x,y,t),-new_box, self.var_player(x, y, t+1)]
                                    self.cnf.append(temp_)# for player condition at t+!
                                    self.cnf.append(temp_clause)#for player condition at t
        #all boxes should be covered
        # For each timestep, player must be in exactly one cell (non-wall)
        for t in range(self.T + 1):
            player_vars = []
            for x in range(self.N):
                for y in range(self.M):
                    if self.grid[x][y] != '#':  # valid cell
                        player_vars.append(self.var_player(x, y, t))
    # At least one cell
            self.cnf.append(player_vars)
    # At most one cell (pairwise)
            for i in range(len(player_vars)):
                for j in range(i + 1, len(player_vars)):
                    self.cnf.append([-player_vars[i], -player_vars[j]])

# For each box at each timestep  should be in one of the cells
        for b in range(self.num_boxes):
            for t in range(self.T + 1):
                box_vars = [] # temporary list to store the ids as union instead of conjunction
                for x in range(self.N):
                    for y in range(self.M):
                        if self.grid[x][y] != '#':  # valid cell
                            box_vars.append(self.var_box(b, x, y, t))
        # At least one cell
                self.cnf.append(box_vars) # box shpuld be in one of the cells(union) and that should be non-wall
        # At most one cell (pairwise)
            for i in range(len(box_vars)):
                for j in range(i + 1, len(box_vars)):
                    self.cnf.append([-box_vars[i], -box_vars[j]]) 

        # 2 boxes cant be in a same cell
        num_boxes=len(self.boxes)
        for i in range(n):
            for j in range(m):
                for t in range(self.T+1):
                    for bx1 in range(num_boxes):
                        for bx2 in range(bx1+1, num_boxes):
                            self.cnf.append([-self.var_box(bx1,i,j,t), -self.var_box(bx2,i,j,t)])# if bx1 at i,j at t then bx2 cant be at i,j at t
      
    #no overlao between a box and player
        for t in range(self.T+1):
            for x in range(self.N):
                for y in range(self.M):
                    if self.grid[x][y] == '#':  # skip walls
                        continue
                    for b in range(self.num_boxes):
                # player(x,y,t) and box(b,x,y,t) cannot both be true
                        self.cnf.append([
                            -self.var_player(x, y, t),
                            -self.var_box(b, x, y, t) # if player at x1,y1 at t then box cant be at x2,y2 at t
                        ])

        #at time T all the boxes should be in one of the goals
        for b in range(lenbox):
            fbox=[] # temporary list to store the ids as union instead of conjunction
            for j in range(lengoal):
                
                va=self.var_box(b,self.goals[j][0],self.goals[j][1],self.T)
                fbox.append(va)

            self.cnf.append(fbox)
        #boxes cant be in 2 cells same time
        for t in range(self.T+1):
            for b in range(len(self.boxes)):
                for x1 in range(self.N):
                    for y1 in range(self.M):
                        if self.grid[x1][y1] == '#':
                            continue
                        for x2 in range(self.N):
                            for y2 in range(self.M):
                                if (x1, y1) != (x2, y2) and self.grid[x2][y2] != '#':
                                    self.cnf.append([
                -self.var_box(b, x1, y1, t),# if at x1,y1 at t then cant be at x2,y2 at t
                -self.var_box(b, x2, y2, t)
              ])
          # player cant be at different cells at the same time
        for t in range(self.T+1):
            
                for x1 in range(self.N):
                    for y1 in range(self.M):
                        if self.grid[x1][y1] == '#':
                            continue
                        for x2 in range(self.N):
                            for y2 in range(self.M):
                                if (x1, y1) != (x2, y2) and self.grid[x2][y2] != '#':
                                    self.cnf.append([
                -self.var_player( x1, y1, t), # if at x1,y1 at t then cant be at x2,y2 at t
                -self.var_player( x2, y2, t)
              ])

        return self.cnf

def decode(model, encoder):
    N, M, T = encoder.N, encoder.M, encoder.T
    playerpositions = []

    modelset = set(model)
    if encoder.T > 0:
        result = solve_sokoban(encoder.grid, encoder.T-1)
        if result!=-1:  # if SAT solution exists at T-1,if esists we consider that value sonce that is better
            return result

    for t in range(T+1):
        for x in range(N):
            for y in range(M):
                v = encoder.var_player(x, y, t)
                if v in modelset: 
                    
                    playerpositions.append((x, y, t))

    # Sort by time so moves come in order
    

    # Convert to moves
    movements = []
    for i in range(len(playerpositions)-1):
        x1, y1, _ = playerpositions[i]
        x2, y2, _ = playerpositions[i+1]
        #relative to teh present and next positions the movement is decided
        if x2 == x1-1 and y2 == y1:
            movements.append("U")
        elif x2 == x1+1 and y2 == y1:
            movements.append("D")
        elif x2 == x1 and y2 == y1-1:
            movements.append("L")
        elif x2 == x1 and y2 == y1+1:
            movements.append("R")

    return movements




def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1
        
        return decode(model, encoder)
