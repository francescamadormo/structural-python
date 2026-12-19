import math #Python module for math functions, like math.sqrt() and math.atan2()
nodes = {"N1": (0.0, 0.0), "N2": (4.0, 0.0), "N3": (2.0, 3.0)}
members = [("N1", "N2"), ("N2", "N3"), ("N3", "N1")]

for start, end in members: 
    xi, yi = nodes[start]
    xj, yj = nodes[end]

    dx = xj - xi
    dy = yj - yi

    length = math.sqrt(dx**2 + dy**2)
    angle = math.degrees(math.atan2(dy, dx))

    print(f"{start} to {end}: L = {length:.3f} m, angle = {angle:.2f} deg")

    #The f means formatted string (f-string). I allows you to put variables directly inside a piece of text using {}

"""
What's new here:

for start, end in members: Each member is a tuple of two strings, 
and the loop unpacks it straight into two variables. Same trick as x, y = node_a from before.
xi, yi = nodes[start] is two steps in one: the dictionary lookup returns a tuple (x, y), 
and unpacking splits it into two variables.
math.sqrt(...) is the cleaner way to take a square root than ** 0.5. Use it from now on.
f"..." strings (f-strings) let you drop variables straight into text with {}. The :.3f after length means 
"format as a float with 3 decimal places." You'll use these constantly for printing results.
dx and dy are computed once and reused. It's less typing, and it matches the notation you'll see in every 
stiffness matrix derivation.

"""
