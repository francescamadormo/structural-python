#That is a List (ordered, changeable sequence)
loads = [10.0, 25.5, 8.0]   # kN

print(loads[0])       # 10.0  (indexing starts at 0, not 1)
print(loads[-1])      # 8.0   (negative counts from the end)
print(len(loads))     # 3

loads.append(15.0)    # add to the end
loads[1] = 30.0       # change an element

#Tuple (ordered, unchangeable sequence)
node_a = (0.0, 0.0)   # (x, y)
x, y = node_a         # "unpacking": x = 0.0, y = 0.0

#Dictionary
node_coords = {
    "N1": (0.0, 0.0),
    "N2": (4.0, 0.0),
    "N3": (2.0, 3.0),
}

print(node_coords["N3"])        # (2.0, 3.0)
node_coords["N4"] = (6.0, 0.0)  # add a new entry
print("N2" in node_coords)      # True

#Loops
for load in loads:
    print(load * 1.5)     # apply a load factor

for name, (x, y) in node_coords.items():
    print(name, "is at x =", x, "y =", y)


for i in range(3):            # 0, 1, 2
    print(i)

for i, load in enumerate(loads):   # index AND value together
    print(i, load)

#Conditionals
for name, (x, y) in node_coords.items():
    if y == 0.0:
        print(name, "is on the support line")
    elif y > 2.0:
        print(name, "is the apex")
    else:
        print(name, "is somewhere else")

factored = [load * 1.5 for load in loads]
big_loads = [load for load in loads if load > 20]

