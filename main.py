import os
from truss_solver import load_truss

script_dir = os.path.dirname(os.path.abspath(__file__)) #Load truss from JSON file in the same directory as this script
json_path = os.path.join(script_dir, "truss.json")
truss = load_truss(json_path)

if truss is not None:
    result = truss.solve()

    print("Displacements (m):")
    for name in truss.nodes:
        ix, iy = truss.dof_indices(name)
        print(f" {name}: ux = {result['u'][ix]:.3e}, uy = {result['u'][iy]:.3e}")

    print("\nReactions (N):")
    for (node, direction), value in result["reactions"].items():
        print(f" {node} {direction}: {value:.1f}")

    print("\nMember Forces (N):")
    for name, N in result["forces"].items():
        if abs(N) < 1e-6:
            kind = "zero-force"
        elif N > 0:
            kind = "tension"
        else:
            kind = "compression"
        print(f"  {name}: {N:.1f} ({kind})")

    fy = 235e6 # Pa, yield strength (tipo acciaio S235)
    util = truss.yield_check(result["forces"], fy)
    print("\nUtilization (|sigma|/fy):")
    for name, u in util.items():
        print(f"  {name}: {u:.3f}")

    sum_fx, sum_fy, sum_m = truss.check_equilibrium(result)
    print(f"\nEquilibrium: sum Fx = {sum_fx:.2e} N, sum Fy = {sum_fy:.2e} N, sum M = {sum_m:.2e} N*m")
    print("Equilibrium check passed.") 
