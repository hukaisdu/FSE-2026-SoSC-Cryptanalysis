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

#*************
for v in range( 16 ):
    for u in range( 16 ):
        if DDT[v, u] > 0:
            if -log2( abs( DDT[v, u] ) ) == 0:
                Valid.append( toBit( u, 4 ) + toBit( v, 4 ) + [0,0] )
            elif -log2( abs( DDT[v, u] ) ) == 1:
                Valid.append( toBit( u, 4 ) + toBit( v, 4 ) + [0,1] )
                print( "hello " )
            elif -log2( abs( DDT[v, u] ) ) == 2:
                Valid.append( toBit( u, 4 ) + toBit( v, 4 ) + [1,0] )
            elif -log2( abs( DDT[v, u] ) ) == 3:
                Valid.append( toBit( u, 4 ) + toBit( v, 4 ) + [1,1] )

for x in range( 1024 ):
    vec = toBit( x, 10 )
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

X1 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]
Y1 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 64 ) ]

C00 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 16 ) ]
C01 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 16 ) ]

C10 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 16 ) ]
C11 = [ model.addVar( vtype = GRB.BINARY ) for i in range( 16 ) ]

# round 1
# sbox layer
for i in range( 16 ):
    # for each sbox
    # input  ( X0[4i+0], X0[4i+1], X0[4i+2], X0[4i+3] )
    # output ( Y0[4i+0], Y0[4i+1], Y0[4i+2], Y0[4i+3] )
    # cor    ( C0[4i], C1[4i] )
    vec = [ X0[4*i], X0[4*i+1], X0[4*i+2], X0[4*i+3], Y0[4*i], Y0[4*i+1], Y0[4*i+2], Y0[4*i+3], C00[i], C01[i] ] # *
    for ineq in ReducedIneq:
        l = ineq[0]
        for j in range( 10 ): # *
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
    model.addConstr( X1[ P[i] ] == Y0[i] )

# round 2
# sbox layer
for i in range( 16 ):
    # for each sbox
    # input  ( X0[4i+0], X0[4i+1], X0[4i+2], X0[4i+3] )
    # output ( Y0[4i+0], Y0[4i+1], Y0[4i+2], Y0[4i+3] )
    # cor    ( C0[4i], C1[4i] )
    vec = [ X1[4*i], X1[4*i+1], X1[4*i+2], X1[4*i+3], Y1[4*i], Y1[4*i+1], Y1[4*i+2], Y1[4*i+3], C10[i], C11[i] ]
    for ineq in ReducedIneq:
        l = ineq[0]
        for j in range( 10 ):
            l += ineq[j + 1] * vec[j]
        model.addConstr( l >= 0 )


# objective function

cor = 0
for i in range( 16 ):
    cor += 2 * C00[i]
for i in range( 16 ):
    cor += C01[i]

for i in range( 16 ):
    cor += 2 * C10[i]
for i in range( 16 ):
    cor += C11[i]

model.setObjective( cor, GRB.MINIMIZE )

model.addConstr( quicksum( X0 ) >= 1 )

model.optimize()

minobj = model.getObjective().getValue()

print( "The minimum absolute correlation is ", minobj )

print( 'Input of the 1-st round sbox ', end = '\t' )
for i in range( 16 ):
    val = 0
    for j in range( 4 ):
        val += int( round( X0[4 * i + j].X ) ) * ( 1 << (3 - j ) )
    print( f'{val:x}', end = '' )


print()

print( 'Output of the 1-st round sbox ', end = '\t' )
for i in range( 16 ):
    val = 0
    for j in range( 4 ):
        val += int( round( Y0[4*i+j].X ) ) * ( 1 << (3 - j ) )
    print( f'{val:x}', end = '' )

print()

print( 'Pro. of the 1-st round sbox', end = '\t' )
for i in range( 16 ):
    val = 2 * int( round( C00[i].X ) ) + int( round( C01[i].X ) )
    print( f'{val}', end = '' )

print()
print()

print( 'Input of the 2-nd round sbox ', end = '\t' )
for i in range( 16 ):
    val = 0
    for j in range( 4 ):
        val += int( round( X1[4 * i + j].X ) ) * ( 1 << (3 - j ) )
    print( f'{val:x}', end = '' )


print()

print( 'Output of the 2-nd round sbox ', end = '\t' )
for i in range( 16 ):
    val = 0
    for j in range( 4 ):
        val += int( round( Y1[4*i+j].X ) ) * ( 1 << (3 - j ) )
    print( f'{val:x}', end = '' )

print()

print( 'Pro. of the 2-nd round sbox', end = '\t' )
for i in range( 16 ):
    val = 2 * int( round( C10[i].X ) ) + int( round( C11[i].X ) )
    print( f'{val}', end = '' )

print()












