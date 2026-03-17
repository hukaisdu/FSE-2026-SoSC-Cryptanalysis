from gurobipy import *
from present_tables import *
from inequalities import *
from math import *

# handle the LAT
# generate valid points

def toBit( x, length ):
    return list ( map( int, list( bin( x )[2:].zfill(length) ) ) )

Valid = []
Invalid = []

for v in range( 16 ):
    for u in range( 16 ):
        if MPT[v, u] == 1:
            Valid.append( toBit( u, 4 ) + toBit( v, 4 ) )

for x in range( 256 ):
    vec = toBit( x, 8 )
    if vec not in Valid:
        Invalid.append( vec )

Ineq = genIneq( Valid )

#for ineq in Ineq:
#    print( ineq, len(ineq ) )

print( "Number of original inequalities: ", len( Ineq ) )

ReducedIneq = reduce_Ineq( Ineq, Invalid )

print( "Number of inequalities after greedy algorithm: ", len( ReducedIneq ) )

model = Model()

# variables
X0 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]
Y0 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]
Z0 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]

X1 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]
Y1 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]
Z1 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]

# round 1
# key-xor layer
for i in range( 64 ):
    model.addConstr( X0[i] <= Y0[i] )

# sbox layer
for i in range( 16 ):
    # for each sbox
    # input  ( X0[4i+0], X0[4i+1], X0[4i+2], X0[4i+3] )
    # output ( Y0[4i+0], Y0[4i+1], Y0[4i+2], Y0[4i+3] )
    # cor    ( C0[4i], C1[4i] )
    vec = [ Y0[4*i], Y0[4*i+1], Y0[4*i+2], Y0[4*i+3], Z0[4*i], Z0[4*i+1], Z0[4*i+2], Z0[4*i+3] ]
    for ineq in ReducedIneq:
        l = ineq[0]
        for j in range( 8 ):
            l += ineq[j + 1] * vec[j]
        model.addConstr( l >= 0 )

# round 1
# linear layer
P = [
    0, 16, 32, 48, 1, 17, 33, 49, 2, 18, 34, 50, 3, 19, 35, 51,
    4, 20, 36, 52, 5, 21, 37, 53, 6, 22, 38, 54, 7, 23, 39, 55,
    8, 24, 40, 56, 9, 25, 41, 57, 10, 26, 42, 58, 11, 27, 43, 59,
    12, 28, 44, 60, 13, 29, 45, 61, 14, 30, 46, 62, 15, 31, 47, 63
]

for i in range( 64 ):
    model.addConstr( X1[ P[i] ] == Z0[i] )

# round 2
# key-xor
for i in range( 64 ):
    model.addConstr( X1[i] <= Y1[i] )

# sbox layer
for i in range( 16 ):
    # for each sbox
    # input  ( X0[4i+0], X0[4i+1], X0[4i+2], X0[4i+3] )
    # output ( Y0[4i+0], Y0[4i+1], Y0[4i+2], Y0[4i+3] )
    # cor    ( C0[4i], C1[4i] )
    vec = [ Y1[4*i], Y1[4*i+1], Y1[4*i+2], Y1[4*i+3], Z1[4*i], Z1[4*i+1], Z1[4*i+2], Z1[4*i+3] ]
    for ineq in ReducedIneq:
        l = ineq[0]
        for j in range( 8 ):
            l += ineq[j + 1] * vec[j]
        model.addConstr( l >= 0 )


# no objective function

#model.setObjective( cor, GRB.MINIMIZE )

# u0
model.addConstr( quicksum( X0 ) == 63 )
model.addConstr( X0[0] == 0 )

# ur
model.addConstr( quicksum( Z1 ) == 1 )
model.addConstr( Z1[0] == 1 )

model.optimize()

#minobj = model.getObjective().getValue()

status = model.status

if status == GRB.OPTIMAL: # find a solution
    print( 'Not detect an integral distinguisher ' )

elif status == GRB.INFEASIBLE:
    print( 'Detect an integral distinguisher ' )






