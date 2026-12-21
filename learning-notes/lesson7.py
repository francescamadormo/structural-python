"""Lesson 7 - full direct stiffness solve of the triangular truss, then going further:
stresses, a yield check, equilibrium checks, a hand-calc comparison and a deformed-shape plot."""
import math
import numpy as np

def member_geometry(nodes, start, end):
    """Return (length, cos, sin) of the member from node start to node end.

    nodes: dict mapping node ID -> (x, y)
    """
    xi, yi = nodes[start]
    xj, yj = nodes[end]
    dx = xj - xi
    dy = yj - yi
    length = math.sqrt(dx**2 + dy**2)
    return length, dx / length, dy / length

def axial_stiffness(E, A, L):
    """Return axial stiffness k = E*A/L in N/m (E in Pa, A in m^2, L in m)."""
    return E * A / L

def element_matrix(k, c, s):
    """4x4 global-coordinate stiffness matrix of a bar, DOFs [ux_i, uy_i, ux_j, uy_j]."""
    return k * np.array([
        [ c*c,  c*s, -c*c, -c*s],
        [ c*s,  s*s, -c*s, -s*s],
        [-c*c, -c*s,  c*c,  c*s],
        [-c*s, -s*s,  c*s,  s*s],
    ])

# ---------- model ----------
nodes = {"N1": (0.0, 0.0), "N2": (4.0, 0.0), "N3": (2.0, 3.0)}
members = [("N1", "N2"), ("N2", "N3"), ("N3", "N1")]
E = 200e9   # Pa
A = 0.001   # m^2
fy = 250e6  # Pa, yield strength (S250-type steel) - used for the stress check below

node_ids = list(nodes)                                # N1, N2, N3
dof = {n: (2 * i, 2 * i + 1) for i, n in enumerate(node_ids)}   # node -> (x dof, y dof)
ndof = 2 * len(node_ids)

fixed = [dof["N1"][0], dof["N1"][1], dof["N2"][1]]       # pin at N1, roller at N2
free = [d for d in range(ndof) if d not in fixed]

F = np.zeros(ndof)
F[dof["N3"][1]] = -10e3                                # 10 kN downward at N3

# ---------- assemble ----------
K = np.zeros((ndof, ndof))
info = []                                # keep per-member data for later
for start, end in members:
    L, c, s = member_geometry(nodes, start, end)
    k = axial_stiffness(E, A, L)
    idx = [*dof[start], *dof[end]]
    K[np.ix_(idx, idx)] += element_matrix(k, c, s)
    info.append((start, end, L, c, s, k, idx))
    print(f"{start}-{end}: L = {L:.3f} m, k = {k:.3e} N/m")

# ---------- check 0: is the structure stable? ----------
# A mechanism (too few supports or members) makes the reduced matrix singular.
# The determinant of a stiffness matrix is a huge number, so we test the rank instead.
K_ff = K[np.ix_(free, free)]
if np.linalg.matrix_rank(K_ff) < len(free):
    raise ValueError("Reduced stiffness matrix is singular: the truss is a mechanism (check supports/members).")

# ---------- solve ----------
u = np.zeros(ndof)
u[free] = np.linalg.solve(K_ff, F[free])

print("\nDisplacements (m):")
for n in node_ids:
    ux, uy = u[dof[n][0]], u[dof[n][1]]
    print(f"  {n}: ux = {ux:.3e}, uy = {uy:.3e}")

# ---------- reactions ----------
R = K @ u - F
print("\nReactions (N):")
for d in fixed:
    node = node_ids[d // 2]
    print(f"  {node} {'xy'[d % 2]}: {R[d]:.1f}")

# ---------- member forces, stresses and yield check (+ tension, - compression) ----------
print("\nMember results:")
print(f"  {'member':<7}{'N (N)':>10}{'sigma (MPa)':>13}{'util':>7}  type")
N_members = {}
for start, end, L, c, s, k, idx in info:
    ue = u[idx]
    elong = c * (ue[2] - ue[0]) + s * (ue[3] - ue[1])   # change in length of the bar (m)
    N = k * elong
    sigma = N / A                                       # axial stress (Pa)
    util = abs(sigma) / fy                              # utilization: < 1.0 means it doesn't yield
    kind = "tension" if N > 0 else "compression"
    N_members[(start, end)] = N
    print(f"  {start}-{end:<4}{N:>10.1f}{sigma / 1e6:>13.2f}{util:>7.3f}  {kind}")
# Note: compression members can fail by buckling long before yielding.
# Checking that needs the second moment of area I (Euler: N_cr = pi^2 * E * I / L^2).

# ---------- check 1: global equilibrium ----------
# Reactions + applied loads must add up to zero in x and y, and give zero moment.
total = R.copy()
total[free] = 0.0            # R at free DOFs is just round-off noise, ignore it
total += F
sum_fx = total[0::2].sum()   # every even index is an x DOF
sum_fy = total[1::2].sum()   # every odd index is a y DOF
sum_m = sum(nodes[n][0] * total[dof[n][1]] - nodes[n][1] * total[dof[n][0]] for n in node_ids)  # about origin
print(f"\nEquilibrium: sum Fx = {sum_fx:.2e} N, sum Fy = {sum_fy:.2e} N, sum M = {sum_m:.2e} N*m")
assert abs(sum_fx) < 1e-6 and abs(sum_fy) < 1e-6 and abs(sum_m) < 1e-6, "Equilibrium not satisfied!"

# ---------- check 2: compare with a hand calculation ----------
# The truss is statically determinate and symmetric, so statics alone gives the answer:
#   vertical reactions: 5 kN each support
#   joint N3, vertical: 2 * N_diag * sin(theta) = -10 kN  -> N_diag = -5000 / sin(theta)
#   joint N1, horizontal: N_bottom + N_diag * cos(theta) = 0
L_diag = math.sqrt(2.0**2 + 3.0**2)
sin_t, cos_t = 3.0 / L_diag, 2.0 / L_diag
N_diag_hand = -5000.0 / sin_t
N_bottom_hand = -N_diag_hand * cos_t
print(f"Hand calc:   diagonals = {N_diag_hand:.1f} N, bottom chord = {N_bottom_hand:.1f} N")
assert math.isclose(N_members[("N2", "N3")], N_diag_hand, rel_tol=1e-9)
assert math.isclose(N_members[("N3", "N1")], N_diag_hand, rel_tol=1e-9)
assert math.isclose(N_members[("N1", "N2")], N_bottom_hand, rel_tol=1e-9)
print("Stiffness method matches the hand calculation.")

# ---------- deformed shape plot ----------
try:
    import matplotlib.pyplot as plt
except ImportError:
    print("\n(matplotlib not installed - skipping the plot. Install it with: py -m pip install matplotlib)")
else:
    scale = 0.5 / np.abs(u).max()     # magnify displacements so the biggest one looks like 0.5 m
    fig, ax = plt.subplots()
    for start, end, L, c, s, k, idx in info:
        xi, yi = nodes[start]
        xj, yj = nodes[end]
        ax.plot([xi, xj], [yi, yj], color="grey", linestyle="--")                  # original
        ax.plot([xi + scale * u[idx[0]], xj + scale * u[idx[2]]],
                [yi + scale * u[idx[1]], yj + scale * u[idx[3]]],
                color="red" if N_members[(start, end)] > 0 else "blue", linewidth=2)  # deformed
    for n, (x, y) in nodes.items():
        ax.annotate(n, (x, y), textcoords="offset points", xytext=(5, 5))
    ax.set_title(f"Deformed shape (x{scale:.0f}) - red = tension, blue = compression")
    ax.set_aspect("equal")
    plt.show()
