import numpy as np

np.set_printoptions(
    linewidth=np.inf,
    threshold=np.inf
)

def preceq(x, u):
    if x & u == x:
        return 1
    else:
        return 0

def dot( x, y ):
    z = x & y
    res = 0
    for i in range( 4 ):
        res ^= z >> i & 1
    return res

present_sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]

transition_matrix = np.zeros( (16, 16), dtype = np.float64 )

LAT = np.zeros( (16, 16), dtype = np.float64 )
DDT = np.zeros( (16, 16), dtype = np.float64 )
MPT = np.zeros( (16, 16), dtype = np.int8 )

LAT_classical = np.zeros( (16, 16), dtype = np.float64 )
DDT_classical = np.zeros( (16, 16), dtype = np.float64 )

for u in range( 16 ):
    transition_matrix[present_sbox[u], u] = 1

#######################################################################
# change-of-basis matrix of linear basis
H = np.zeros( (16, 16), dtype = np.float64 )

for v in range( 16 ):
    for u in range( 16 ):
        H[v, u] = (-1)**dot(v, u)

LAT = np.linalg.inv( H ) @ transition_matrix @ H

#classical method to generate LAT
for u in range( 16 ):
    for v in range( 16 ):
        for x in range( 16 ):
            if dot( u, x ) == dot( v, present_sbox[x] ):
                LAT_classical[ v, u ] += 1
            else:
                LAT_classical[ v, u ] -= 1

LAT_classical = LAT_classical/16


#######################################################################
QuasiDDT = np.zeros( (16 * 16, 16 * 16), dtype = np.float64 )

Quasi_matrix = np.zeros( (16 * 16, 16 * 16), dtype = np.float64 )
# transition matrix under the standard basis
for x in range( 16 ):
    for D in range( 16 ):
        Quasi_matrix[ present_sbox[x] * 16 + present_sbox[ x ] ^ present_sbox[ x ^ D ], x * 16 + D ] = 1

# Quasidifferential basis
H = np.zeros( (16 * 16, 16 * 16), dtype = np.float64 )

for v in range( 16 ):
    for b in range( 16 ):
        for u in range( 16 ):
            for a in range( 16 ):
                if a == b:
                    H[ v * 16 + b, u * 16 + a ] = (-1)**dot( v, u )

QuasiDDT = np.linalg.inv( H ) @ Quasi_matrix @ H

DDT = QuasiDDT[0:16, 0:16] # force u = v = 0

for u in range( 16 ):
    for x in range( 16 ):
        DDT_classical[present_sbox[x] ^ present_sbox[x ^ u], u] += 1

DDT_classical /= 16


MPT = np.zeros( (16, 16), dtype = np.int8 )
for u in range( 16 ):
    for v in range( 16 ):
        for x in range( 16 ):
            if preceq( x, u ) == 1 and preceq( v, present_sbox[ x ] ):
                MPT[v, u] ^= 1

#######################################################################
# integral basis
H = np.zeros( (16, 16), dtype = np.int8 )

for v in range( 16 ):
    for u in range( 16 ):
        H[v, u] = preceq( u, v )

MPT = np.linalg.inv( H ) @ transition_matrix @ H

MPT = MPT % 2

#print( MPT )

'''
for v in range( 16 ):
    for u in range( 16 ):
        if u < 15:
            print( int( 16 * LAT[v, u] ), end = '&' )
        else:
            print( int( 16 * LAT[v, u] ), end = r'\\' )
            print()
'''




