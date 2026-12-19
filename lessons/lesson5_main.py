import os                                              #All imports should be at the top of the file
import numpy as np
from truss_solver import load_truss, Truss, Section

script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, "truss.json")
truss = load_truss(json_path)

if truss is not None:
    print(f"Total length: {truss.total_length():.3f}")
    print(f"Restrained DOFs: {truss.restrained_dofs()}")

    m1 = truss.members[0]
    print(m1.name, m1.node_i.name, "->", m1.node_j.name)
    print(m1.stiffness_matrix())

    K = truss.global_stiffness_matrix()
    print(K)
    print("Shape:", K.shape)
    print("Symmetric:", np.allclose(K, K.T))
    print(K.sum(axis=1))  #prints the sum of each row
    "we do this last check to see if the matrix is balanced, if the sum of each row is zero, then it's balanced"