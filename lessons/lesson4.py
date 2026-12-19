import math
class Node:
    def __init__(self, name, x, y): #is the constructor, it runs when I write Node("N1", 0.0, 0.0)
                                    #and stores the name and coordinates as attributes
        self.name = name            #no need to call it, Python runs __init__ behind the scenes
        self.x = x
        self.y = y

n1 = Node("N1", 0.0, 0.0)
n2 = Node("N2", 4.0, 0.0)  

"""Names and attibutes can be modified freely after creation"""
print(n1.x)  # 0.0
n2.x = 5.0 # change the x coordinate of n2

"""__init__ is the constructor: it runs automatically
 when you write Node(...). It sets up the object's data.
 """
"""self means "this particular object." Every method takes it as the
 first argument, and Python fills it in for you. (lo callo, dico che esiste sto oggetto)
 self.name = name is the act of saving the input permanently onto the object.
 Inside __init__, self.x = x stores the argument on the object as an attribute."""

class Member:
    def __init__(self, name, node_i, node_j, E, A):
        self.name = name
        self.node_i = node_i # Node object, not a string
        self.node_j = node_j 
        self.E = E           # Pa
        self.A = A           # m^2
        """You're not storing coordinates directly in Member,
        you're storing a link/reference to a Node object that already exists elsewhere."""

    def length(self):
        dx = self.node_j.x - self.node_i.x
        dy = self.node_j.y - self.node_i.y
        return math.sqrt(dx**2 + dy**2)

    def direction(self):
        """Return (cos, sin) of the member's angle."""
        L = self.length()                               #Empty () (aside from self) means the method
                                                        #takes no extra input besides the object itself.
                                                        #Significa che applico il metodo length in un'altra fun
        dx = self.node_j.x - self.node_i.x
        dy = self.node_j.y - self.node_i.y
        return dx / L, dy / L  

    def axial_stiffness(self):
        """Return axial stiffness EA/L of the member."""
        L = self.length()
        return self.E * self.A / L

    def __repr__(self):
        return f"Node{self.name}, x={self.x}, y={self.y}"
        """repr controls how Python represents the object when you inspect it
        it's for readability/debugging"""

class Truss:              #Constructor for a container class
                          #a brand new blank truss without anything
    def __init__(self):
        self.nodes = {}   #empty dictionary
        self.members = [] #empty list of Member objects

    def add_node(self, name, x, y): #This attibute adds things to the "empty boxes []{}"
        node = Node(name, x, y)     #Is the constructor for the Node class, it creates a new Node object
        self.nodes[name] = node     #[] cause the dict {} already exists
        return node                 #hand it back the value, so it can be used immediately

    def add_member(self, name, start, end, E, A):
        member = Member(name, self.nodes[start], self.nodes[end], E, A)
        self.members.append(member)
        return member
    
    def dof_indices(self, node_name):
        """Global DOF[degree of freedom] indices (x, y) for a node, 0-based."""
        index = list(self.nodes).index(node_name)       #"list(self.nodes)" turns the dict into a list of keys (N1,...)
                                                        #.index(node_name) finds the position of the node name in that list
        return 2 * index, 2 * index + 1                 #means: Take this node's position number, 
                                                        #double it to get its x-slot,and double-plus-one to get its y-slot

truss = Truss()                 #builds an empty truss
truss.add_node("N1", 0.0, 0.0)
truss.add_node("N2", 4.0, 0.0)
truss.add_node("N3", 2.0, 3.0)  #.add_node tells the truss to create a new Node object and store it in the truss's nodes dictionary

E, A = 200e9, 0.01
truss.add_member("M1", "N1", "N2", E, A)
truss.add_member("M2", "N2", "N3", E, A)
truss.add_member("M3", "N3", "N1", E, A)

for m in truss.members:
    c, s = m.direction()
    print(f"{m.name}: {m.node_i.name}-{m.node_j.name}" 
          f"L = {m.length():.3f}  cos = {c:.3f}  sin = {s:.3f}"
          f"k = {m.axial_stiffness():.3e}")

for name in truss.nodes:
    print(name, truss.dof_indices(name))