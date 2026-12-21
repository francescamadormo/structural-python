"""In this file there's everything that stays the same no matter which truss you use"""
import math
import json
import numpy as np

#"__init__" is the function Python automatically calls when you create a new Node
class Node:
    def __init__(self, name, x, y, fix_x=False, fix_y=False): 
        self.name = name
        self.x = x
        self.y = y
        self.fix_x = fix_x
        self.fix_y = fix_y

        #fix_x=False, fix_y=False are both default arguments

    def __repr__(self):
        return f"Node({self.name}, x={self.x}, y={self.y})" #repr controls how Python represents the object when you inspect it
                                                            #it's for readability/debugging

class Section:
    def __init__(self, name, A, I=0.0):
        self.name = name
        self.A = A
        self.I = I

class Member:
    def __init__(self, name, node_i, node_j, E, section):
        self.name = name
        self.node_i = node_i
        self.node_j = node_j
        self.E = E
        self.section = section

    def length(self):
        dx = self.node_j.x - self.node_i.x
        dy = self.node_j.y - self.node_i.y
        return math.sqrt(dx**2 + dy**2)

    def direction(self):
        L = self.length()
        dx = self.node_j.x - self.node_i.x
        dy = self.node_j.y - self.node_i.y
        return dx / L, dy / L

    def axial_stiffness(self):
        return self.E * self.section.A / self.length()

    def stiffness_matrix(self): #4x4 element stiffness matrix in global coordinates
        c, s = self.direction()
        k_axial = self.axial_stiffness()
        v = np.array([c, s, -c, -s])
        return k_axial * np.outer(v, v)


class Truss:
    def __init__(self):   #Constructor for a container class
                          #a brand new blank truss without anything
        self.nodes = {}
        self.members = []
        self.loads = {} #node name -> (fx, fy), filled in by add_load

    def add_node(self, name, x, y, fix_x=False, fix_y=False):
        if name in self.nodes:
            raise ValueError(f"Node '{name}' already defined")
        node = Node(name, x, y, fix_x, fix_y)
        self.nodes[name] = node
        return node

    def add_member(self, name, start, end, E, section):
        if start not in self.nodes:
            raise ValueError(f"Node '{start}' not defined")
        if end not in self.nodes:
            raise ValueError(f"Node '{end}' not defined")
        if start == end:
            raise ValueError(f"Member '{name}' connects a node to itself")
        member = Member(name, self.nodes[start], self.nodes[end], E, section)
        self.members.append(member)
        return member

    def add_load(self, node_name, fx=0.0, fy=0.0):
        """Apply a nodal load to an existing node (fx, fy in the same force units you use for E*A,
        e.g. N if E is in Pa and A in m^2. Calling this again on the same node adds to, not replaces, any existing load there."""

        if node_name not in self.nodes:
            raise ValueError(f"Node '{node_name}' not defined")
        fx0, fy0 = self.loads.get(node_name, (0.0, 0.0))
        self.loads[node_name] = (fx0 + fx, fy0 + fy)

    def dof_indices(self, node_name):
        index = list(self.nodes).index(node_name)
        return 2 * index, 2 * index + 1

    def total_length(self):
        return sum(m.length() for m in self.members)

    def restrained_dofs(self):
        dofs = []                              #starts an empty list of restrained DOFs
        for name, node in self.nodes.items():  #.items() gives you both the key and the value together
            ix, iy = self.dof_indices(name)
            if node.fix_x:                     #means if this node's x movement is fixed?
                dofs.append(ix)                #adds this node to the list of restrained DOFs
            if node.fix_y:
                dofs.append(iy)
        return dofs

    def free_dofs(self):
        """DOFs that are NOT restrained - the complement of restrained_dofs"""
        restrained = set(self.restrained_dofs())
        n_dofs = 2*len(self.nodes)
        return [d for d in range(n_dofs) if d not in restrained]

    def load_vector(self):
        """Assemble the global force vector F from self.loads"""
        n_dofs=2*len(self.nodes)
        F=np.zeros(n_dofs)
        for node_name, (fx, fy) in self.loads.items():
            ix, iy = self.dof_indices(node_name)
            F[ix] += fx
            F[iy] += fy
        return F

    def global_stiffness_matrix(self):
        n_dofs = 2*len(self.nodes)  #2 DOFs per node
        K = np.zeros((n_dofs, n_dofs))

        for m in self.members:
            k_e = m.stiffness_matrix()
            dofs_i = self.dof_indices(m.node_i.name)
            dofs_j = self.dof_indices(m.node_j.name)
            dofs = [dofs_i[0], dofs_i[1], dofs_j[0], dofs_j[1]]

            for a in range(4):
                for b in range(4):
                    K[dofs[a], dofs[b]] += k_e[a, b]
                    #The += matters: N2 is shared between M1 and M2, so N2's stiffness
                    #in the final matrix is the sum of both members' contributions there,
                    #not just whichever one got written last.
        return K

    def solve(self):
        """Solve the truss for nodal displacements, reactions, and member axial forces. Returns a 
        dict with keys 'u', 'reactions', 'forces'."""
        K = self.global_stiffness_matrix()
        F = self.load_vector()
        free = self.free_dofs()

        n_dofs=2*len(self.nodes)

        # --------------stability check----------------
        # A mechanism (too few supports or members) makes the reduced matrix singular
        K_ff = K[np.ix_(free, free)]
        if np.linalg.matrix_rank(K_ff) < len(free):
            raise ValueError("Reduced stiffness matrix is singular: the truss is a mechanism (unstable) (check supports/members).")
       
        u = np.zeros(n_dofs)
        u[free] = np.linalg.solve(K_ff, F[free])  # K_ff pulls out the rows /cols
                                                  #for the free DOFs only this is "partition K and F by free/fixed DOFs" step
        R = K @ u - F #full reaction vector; nonzero only at restrained DOFs

        reactions = {}
        for d in self.restrained_dofs():
            node_name = list(self.nodes)[d // 2]    #integer division to get the node index from the DOF index
            direction = "x" if d % 2 == 0 else "y"  #even DOFs are x, odd DOFs are y
            reactions[(node_name, direction)] = R[d]

        forces = {}
        for m in self.members:
            ix, iy = self.dof_indices(m.node_i.name)
            jx, jy = self.dof_indices(m.node_j.name)
            u_i = np.array([u[ix], u[iy]])
            u_j = np.array([u[jx], u[jy]])
            c, s = m.direction()
            elongation = (u_j - u_i) @ np.array([c, s])  #dot product of elongation vector with member direction
            forces[m.name] = m.axial_stiffness() * elongation
            #positive = tension, negative = compression
        return {"u": u, "reactions": reactions, "forces": forces} 

    def stresses(self, forces):
        """Given the 'forces' dict from solve(), return axial stress (Pa) per member"""
        return {m.name: forces[m.name] / m.section.A for m in self.members}

    def yield_check(self, forces, fy):
        """Given the 'forces' dict from solve() and a yield strength fy (Pa), return the utilization |sigma|/fy per
        member. <1.0 means it doesn't yield.
        Note: compression members can fail by buckling well before yielding - this check alone doesn't cover that.        """
        stresses = self.stresses(forces)
        return {name: abs(sigma) / fy for name, sigma in stresses.items()}

    def check_equilibrium(self, result, tol=1e-6):
        """Verify global equilibrium from a solve() result: sum Fx, sum Fy and sum of moments about the origin should
        all be ~0. Raises AssertionError if not within tol. Returns (sum_fx, sum_fy, sum_m)"""

        n_dofs = 2*len(self.nodes)
        F = self.load_vector()
        R = np.zeros(n_dofs)
        for (node_name, direction), value in result["reactions"].items():
            ix, iy = self.dof_indices(node_name)
            R[ix if direction == "x" else iy] = value

        total = R + F
        sum_fx = total[0::2].sum()  #sum of all x forces
        sum_fy = total[1::2].sum()  #sum of all y forces
        sum_m = sum (node.x * total[self.dof_indices(name)[1]] - node.y * total[self.dof_indices(name)[0]]
                         for name, node in self.nodes.items()
            )
        assert abs(sum_fx) < tol and abs(sum_fy) < tol and abs(sum_m) < tol, \
                f"Equilibrium check failed: sum_fx={sum_fx:.2e}, sum_fy={sum_fy:.2e}, sum_m={sum_m:.2e}"
        return sum_fx, sum_fy, sum_m

        
def build_truss_from_dict(data):               #this isn't a method, it's a standalone funtion
    """Build a Truss from a dict shaped like the JSON schema (nodes/members).
    Data is expected to be a dict loaded from a JSON file"""
    truss = Truss()
    for name, n in data["nodes"].items():
        truss.add_node(name, n["x"], n["y"], n.get("fix_x", False), n.get("fix_y", False))
        #n.get("fix_x", False) means: look for the key "fix_x" in the node's dict,
        # and if it's not there, use False as the default value. This way, if a node doesn't specify fix_x or fix_y,
        # it will default to being free in that direction.
    for m in data["members"]:                  #m is a whole dictionary representing one member's data
        section = Section(m["name"], m["A"])
        truss.add_member(m["name"], m["start"], m["end"], m["E"], section)
    # Loads are optional: if the file has no "loads" section, the truss is simply unloaded. If it does, we add them.
    for node_name, load in data.get("loads", {}).items():
        truss.add_load(node_name, load.get("fx", 0.0), load.get("fy", 0.0))
    return truss

def load_truss(filepath):
    """Load a Truss from a JSON file. Returns None and prints a message on failure."""
    try:                                                #try/except introduces error handling
        with open(filepath, "r") as f:                  #"r" opens a file for reading
            data = json.load(f)
    except FileNotFoundError:                           #if the open() fails don't crash, print this instead
        print(f"Error: {filepath} not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: {filepath} is not valid JSON.")
        return None
    return build_truss_from_dict(data)

