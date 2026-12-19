import math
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

nodes = {"N1": (0.0, 0.0), "N2": (4.0, 0.0), "N3": (2.0, 3.0)}
members = [("N1", "N2"), ("N2", "N3"), ("N3", "N1")]

def axial_stiffness(E, A, L):
    """Axial stiffness EA/L of a bar. Units: E [Pa], A [m^2], L [m] -> N/m."""
    """Where: E: Young's modulus in Pa (N/m^2)
    A: cross-sectional area in m^2
    L: member length in m
    Returns k in N/m."""

    return E * A / L

E=200e9  # Pa
A=0.01  # m^2 

for start, end in members:
    L, c, s = member_geometry(nodes, start, end)
    k = axial_stiffness(E, A, L)
    print(f"{start}-{end}: L = {L:.3f} m, cos = {c:.3f}, sin = {s:.3f}, k = {k:.3f} N/m")
    