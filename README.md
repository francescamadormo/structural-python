# 2D Truss Solver

A Python implementation of the direct stiffness method for 2D pin-jointed
trusses. Given a set of nodes, members, supports and loads, it assembles
the global stiffness matrix, solves for nodal displacements, and recovers
support reactions and member axial forces.

Built as a learning project while studying computational structural
analysis, with the goal of understanding the method at the matrix level
rather than treating it as a black box.

## Features

- Object-oriented model: `Node`, `Section`, `Member`, `Truss`
- Load trusses from a simple JSON schema (nodes, members, supports)
- Global stiffness matrix assembly from per-member 4x4 stiffness matrices
- Stability check: verifies the reduced stiffness matrix is full rank
  before solving, catching mechanisms (under-restrained structures)
- Full solve: nodal displacements, support reactions, member axial forces
- Stress and yield utilization check per member
- Global equilibrium check (sum of forces and moments) as an independent
  sanity check on the solution

## Example

```python
from truss_solver import load_truss

truss = load_truss("truss.json")
truss.add_load("N3", fy=-10e3)   # 10 kN downward at node N3

result = truss.solve()
print(result["forces"])          # axial force per member, N
print(result["reactions"])       # support reactions, N
```

See `main.py` for a full worked example, including the yield check and
equilibrium verification.

## Verification

Results for the example triangular truss have been checked against an
independent hand calculation (statics at each joint), and match the
stiffness-method output. See `lessons/lesson7.py` for the comparison.

## Project structure

```
truss_solver.py   core library: Node, Section, Member, Truss
main.py           worked example: load a truss, solve, print results
truss.json        example truss definition
lessons/          step-by-step scripts written while learning the method
```

## Requirements

```
pip install -r requirements.txt
```

## Roadmap

- Buckling check for compression members (Euler critical load)
- Multiple load cases
- Deformed shape plotting
- Beam/frame elements with bending stiffness
