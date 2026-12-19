import os
print("Looking in:", os.getcwd())
print("Files here:", os.listdir())

import numpy as np
from truss_solver import Truss, Section, load_truss

script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, "truss.json")
truss = load_truss(json_path)

loads = np.array([10.0, 25.0, 8.0, 15.0])
print(loads.sum())
print(loads * 1.4)
print(loads[loads > 12.0])

# --- Part B: test the real member stiffness matrix ---
if truss is not None:
    print(f"Total length: {truss.total_length():.3f}")
    print(f"Restrained DOFs: {truss.restrained_dofs()}")

    m1 = truss.members[0]
    print(m1.name, m1.node_i.name, "->", m1.node_j.name)
    print(m1.stiffness_matrix())