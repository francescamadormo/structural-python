def bad(load, factor):
    print(load * factor)     # shows it on screen, returns nothing

def good(load, factor):
    return load * factor     # hands the value back

x = bad(10, 1.5)    # x is None
y = good(10, 1.5)   # y is 15.0

def rectangle_properties(b, h):
    area = b * h
    inertia = b * h**3 / 12
    return area, inertia

A, I = rectangle_properties(0.3, 0.5)

def axial_stiffness(E, A, L):
    return E * A / L

k = axial_stiffness(E=200e9, A=0.001, L=4.0)   # named: order no longer matters

def factored_load(load, factor=1.5):
    return load * factor

#Naming arguments at the call site makes code self-documenting.
#You can also give defaults:
factored_load(10.0)         # uses 1.5
factored_load(10.0, 1.2)    # overrides it

def axial_stiffness(E, A, L):
    """Axial stiffness EA/L of a bar. Units: E [Pa], A [m^2], L [m] -> N/m."""
    return E * A / L

