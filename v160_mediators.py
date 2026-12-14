"""Necessary charge and metric conditions for two microscopic mediator classes."""

import sympy as sp


def certificate(p):
    # Order C,T,D,E. Relax the charge constraints from the linear terms
    # to allow charged f and u. The two cubic coefficients are neutral.
    Y = sp.Matrix([[2,0,1,0],[1,1,0,1]])
    kernel = sp.Matrix([[1,0],[0,1],[-2,0],[-1,-1]])
    if Y*kernel!=sp.zeros(2) or Y.rank()!=2 or kernel.rank()!=2:
        raise AssertionError("cubic charge constraints")
    # Constant positive Kähler metric and a holomorphic chiral embedding
    # yield a log norm. Verify the Gram determinant identity symbolically.
    x = sp.Matrix(sp.symbols("x0:3"))
    y = sp.Matrix(sp.symbols("y0:3"))
    a = sp.Matrix(sp.symbols("a0:3"))
    b = sp.Matrix(sp.symbols("b0:3"))
    h,j = x+sp.I*y,a+sp.I*b
    gram = (h.H*h)[0]*(j.H*j)[0]-(h.H*j)[0]*(j.H*h)[0]
    minors = [h[i]*j[k]-h[k]*j[i] for i in range(3) for k in range(i)]
    # Explicit formal conjugation, independent of any charge assignment.
    rules = {sp.conjugate(z):z for v in (x,y,a,b) for z in v}
    if sp.expand((gram-sum(z*sp.conjugate(z) for z in minors)).subs(rules))!=0:
        raise AssertionError("Gram identity failed")
    # The contact needed at the paired point is the same for all four.
    k = p["background"]["d0"]/p["background"]["rho"]
    # Charge vectors on (X,zeta,C), including the charge of W as a last column.
    x_source = sp.Matrix([[1,0,0,-1]])
    orient = sp.Matrix([[0,1,2,0]])
    combined = x_source+orient
    return dict(cubics=[[int(z) for z in row] for row in Y.tolist()],basis=[[int(z) for z in row] for row in kernel.tolist()],gram_checked=True,
                required_weighted_k=[float(k)*int(v) for v in Y*sp.ones(4,1)],
                neutral_f_dangerous_row=[int(z) for z in combined])
