from sage.all import *

#
def genIneq( vecs ):
    polyhedron = Polyhedron ( vertices = vecs )
    ineqs = polyhedron.inequalities_list ()

    eqs = polyhedron.equations_list ()
    if len( eqs ) > 0:
        print( eqs )
        raise Exception( "Equations need to be handled " )
    return ineqs

#
def isTrue( u, x ):
    if len(u) != len(x) + 1:
        print( u )
        print( x )

        raise ValueError(f"Dimension mismatch: ineq has {len(u)} coeffs, point has {len(x)} dims.")

    l = u[0]
    Len = len( x )
    for i in range( Len ):
        l += u[ i + 1 ] * x[ i ]
    if l >= 0:
        return True
    else:
        return False

# use greedy algorithm to reduce the inequalities
def select_Ineq(Ineq, Invalid):
    best_ineq = None
    best_points = []
    max_count = -1

    for ineq in Ineq:
        current_points = []
        count = 0

        for x in Invalid:
            # 如果不满足不等式 (isTrue 返回 False)，则该点被此不等式“捕获”
            if not isTrue(ineq, x):
                count += 1
                current_points.append(x)

        # 贪心核心：寻找覆盖点数最多的不等式
        if count > max_count:
            max_count = count
            best_ineq = ineq
            best_points = current_points

            # 优化：如果已经覆盖了所有剩余点，提前结束
            if max_count == len(Invalid):
                break

    return best_ineq, best_points

def reduce_Ineq(Ineq, Invalid):
    Reduced = []
    current_invalid = Invalid

    iteration = 0
    while len(current_invalid) > 0:
        iteration += 1
        max_ineq, points = select_Ineq(Ineq, current_invalid)

        try:
            points_set = set(tuple(p) if isinstance(p, list) else p for p in points)
            current_invalid = [x for x in current_invalid if (tuple(x) if isinstance(x, list) else x) not in points_set]
        except TypeError:
            current_invalid = [x for x in current_invalid if x not in points]
        Reduced.append(max_ineq)

    return Reduced


















