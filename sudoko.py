"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List
def uniqueid(a:int,b:int,d:int)-> int:
    return 100*(a)+10*b+d
    
def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""
    cnf = CNF()
    #to check that in a row every number is present
    
    for i in range(1,10):
        
        for d in range(1,10):
            pcell=[] #this is used so that we can append them by union rather than conjunction
            for j in range(1,10):
                pcell.append(uniqueid(i,j,d))
    
            cnf.append(pcell)
# to check each columns has every number 
    for j in range(1,10):
        
        for d in range(1,10):
            pcell=[] #this is used so that we can append them by union rather than conjunction
            for i in range(1,10):
                pcell.append(uniqueid(i,j,d))
    
            cnf.append(pcell)
    #for block (3*3),every block must contain evry number
    for r in range(0,3):
        for c in range(0,3):
            for d in range(1, 10):  # digit
                blockcell = [] #this is used so that we can append them by union rather than conjunction
                for i in range(1+r*3,4+r*3):
                    for j in range(1+c*3,4+c*3):
                        blockcell.append(uniqueid(i, j, d))
                        
                cnf.append(blockcell)  
            
    #To ensure that no two numbers are in a single cell
    for r in range(1,10):
        for c in range (1,10):
            for d1 in range(1,10):
                for d2 in range(d1+1,10):
                    cnf.append([-uniqueid(r,c,d1),-uniqueid(r,c,d2)])
    #each cell must contain atleast a digit
    for r in range(1,10):
        for c in range (1,10):
            pcell=[] #this is used so that we can append them by union rather than conjunction
            for d1 in range(1,10):
                pcell.append(uniqueid(r,c,d1))
            cnf.append(pcell)

    #now taking the inputs(appending predeclared ids)
    for r in range(1,10):
        for c in range(1,10):
            d=grid[r-1][c-1]
            if(d!=0): #if it is 0 implies it is not declared ,doesnt have any initial position
                cnf.append([uniqueid(r,c,d)])
            
    solver = Solver(name='glucose3')
    solver.append_formula(cnf)
    ans = [[0 for _ in range(9)]for _ in range(9)]

    if solver.solve():
        model = solver.get_model()
        print("Satisfiable")
        
        
        for x in model:
          r=x//100 # getting the row
          s=(x%100)//10 # getting the column value for respective id i.e tenth place
          d=x%10 #getting the digit present by units place
          if 1<=r<=9 and 1<=s<=9 and 1<=d<=9:
            ans[r-1][s-1]=d
        return ans
    else:
        
        return ans

    # TODO: implement encoding and solving using PySAT
    pass