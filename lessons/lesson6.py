import numpy as np

from Fun_Triangular_Truss import axial_stiffness       #numpy is a library for numerical computing in Python

K = np.array([
    [4.0, -2.0],
    [-2.0, 4.0]
])

print(K.shape)  #prints the shape of the array, which is (2, 2)
print(K[0, 0])  #prints the element in the first row and first column
print(K[0, 1])  #prints the element in the first row and second column
print(K[1, :])  #prints the whole second row
print(K[:, 0])  #prints the whole first column
#K[row, col] and : means "everything along this axis"

#####
#Building arrays of zeros, and filling them in
K = np.zeros((4, 4))
print(K)
K[0, 0] = 5.0
K[1, 1] = 3.0

#####
#Matrix multiplication - the critical gotcha
A = np.array([[1.0, 2.0], [3.0, 4.0]])
B = np.array([[5.0, 6.0], [7.0, 8.0]])
print(A * B)  #elementwise multiplication
print(A @ B)  #real matrix multiplication
print(np.matmul(A, B)) #same as @

#####
#Outer product - or what exactly builds the stiffness matrix
c, s = 0.6, 0.8              #example direction
v = np.array([c, s, -c, -s]) #vector of direction cosines
k_matrix = np.outer(v, v)    #outer product of v with itself {prodotto esterno di v*v_trasposto}
print(k_matrix)
"""[[ 0.36  0.48 -0.36 -0.48]
   [ 0.48  0.64 -0.48 -0.64]
   [-0.36 -0.48  0.36  0.48]
   [-0.48 -0.64  0.48  0.64]]"""

E = 200e9  #Pa
A = 0.001   #m^2
L = 4.0     #m
k_axial = axial_stiffness (E, A, L) #scalar
k_e = k_axial * np.outer(v, v)      #stiffness matrix
print(k_e)

######
#Exercise about matrix - basic construction and indexing
M = np.array([
    [2.0, 4.0, 6.0],
    [1.0, 3.0, 5.0],
    [7.0, 8.0, 9.0]
])
print(M.shape)  #prints the shape of the array, which is (3, 3) 
print(M[1, :])  #prints the whole second row (python starts counting from 0, it's 0 based)
print(M[:, 2])  #prints the whole third column (numpy prints it flattened horizontally, but it's a column vector)
print(M[1:, 1:])  #prints the submatrix starting from the second row and second column ->takes the intersection
                    #it's the bottom right 2x2 submatrix of M

print(M.sum())  #prints the sum of all elements in the matrix
print(M.sum(axis=0))  #prints the sum of each column
print(M.sum(axis=1))  #prints the sum of each row



