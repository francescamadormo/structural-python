# 2D Truss Solver (Direct Stiffness Method)
 
A Python solver for plane trusses based on the direct stiffness method.
The truss (nodes, supports, members and loads) is described in a JSON file, so the same solver can analyse any configuration without changing the code.
 
## Method

Linear static analysis of a pin-jointed plane truss with the direct stiffness method, a linear finite element formulation with small displacements. The global stiffness matrix K is assembled directly from the member stiffness matrices, and since the problem is linear the displacements are found by solving a single linear system K·u = F, with no iteration.

Each member is a 1D bar element, so its stiffness has a closed-form expression (k = EA/L in local coordinates, transformed to global coordinates through the direction cosines). The element matrices are therefore written analytically in `stiffness_matrix()`, not computed by numerical integration (e.g. Gauss quadrature) as would be needed for 2D/3D elements.

## What it does
 
- Builds the 4×4 stiffness matrix of each member in global coordinates
- Assembles the global stiffness matrix K
- Applies the supports and solves **K·u = F** for the free degrees of freedom
- Detects unstable trusses (mechanisms) before solving
- Computes support reactions, member axial forces (tension / compression / zero-force) and stresses
- Checks member utilisation against the yield strength
- Verifies global equilibrium (ΣFx = 0, ΣFy = 0, ΣM = 0)
 
## Files
 
| File | Role |
|---|---|
| `truss_solver.py` | The generic solver: classes `Node`, `Section`, `Member`, `Truss` and the JSON loader |
| `truss.json` | The data of one specific truss: geometry, supports, members, loads |
| `main.py` | Loads the JSON, runs the analysis and prints the results |
| `test_truss_solver.py` | Unit tests: results checked against the hand calculation |

## How to run
 
Requires Python 3. The dependencies (NumPy, pytest) are listed in `requirements.txt`.
 
```bash
python -m pip install -r requirements.txt
python main.py
```
 
## Input format
 
```json
{
  "nodes": {
    "N1": {"x": 0.0, "y": 0.0, "fix_x": true, "fix_y": true},
    "N2": {"x": 4.0, "y": 0.0, "fix_y": true},
    "N3": {"x": 2.0, "y": 3.0}
  },
  "members": [
    {"name": "M1", "start": "N1", "end": "N2", "E": 200e9, "A": 0.001}
  ],
  "loads": {
    "N3": {"fy": -10000}
  }
}
```
 
Units: m, N, Pa, m². Missing `fix_x` / `fix_y` default to free; missing `fx` / `fy` default to 0.
 
## Validation against hand calculation
 
Example: triangular truss, span 4 m, height 3 m, pin at N1, roller at N2, vertical load of 10 kN at N3.
E = 200 GPa, A = 10 cm² for all members.
 
| Quantity | Hand calculation | Solver |
|---|---|---|
| Vertical reactions N1, N2 | 5 000 N each (symmetry) | 5 000.0 N / 5 000.0 N |
| Diagonals M2, M3 | −5 000 · √13 / 3 = −6 009.3 N | −6 009.3 N (compression) |
| Bottom chord M1 | 6 009.3 · 2 / √13 = 3 333.3 N | 3 333.3 N (tension) |
| Horizontal displacement N2 | N·L / (E·A) = 6.667 · 10⁻⁵ m | 6.667 · 10⁻⁵ m |
 
Member forces by the method of joints at N3 and N1; displacement of the roller from the elongation of the bottom chord.
The full calculation is in [hand_calculation.pdf](hand_calculation.pdf).
 
## Tests
 
The comparison above is automated in `test_truss_solver.py`, together with checks on equilibrium, unstable trusses, zero-force members and input errors. Run them with:
 
```bash
python -m pytest
```
 
## Limitations
 
- Linear elastic, small displacements, pin-jointed members only
- The utilisation check covers yielding only: compression members may fail by buckling first
 
## Notes
 
Developed with the help of an AI coding assistant. Structural model, test cases and validation against hand calculations by Francesca Madormo.
 
