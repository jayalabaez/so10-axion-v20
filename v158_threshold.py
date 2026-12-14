"""Leading flavon threshold, including its gradient and both CP curvatures."""

from itertools import permutations

import mpmath as mp

from v158_jet import Jet


def trace_kernel(H,start,Q):
    """Tr h(H) as a second-order jet for a real symmetric mass-squared matrix."""
    n = len(H)
    eig,U = mp.eigsy(mp.matrix([[mp.re(x.v) for x in row] for row in H]))
    if min(eig)<=0:
        raise ValueError("nonpositive flavon mass in real loop")
    logs = [mp.log(x/Q**2) for x in eig]
    val = sum(x*x*(l-mp.mpf("1.5")) for x,l in zip(eig,logs))
    hp = [2*x*(l-1) for x,l in zip(eig,logs)]
    dd = mp.matrix(n)
    for i in range(n):
        for j in range(n):
            delta = eig[i]-eig[j]
            dd[i,j] = (2*logs[i] if abs(delta)<mp.mpf("1e-40")*eig[i]
                       else (hp[i]-hp[j])/delta)
    def matrix(name,k):
        return mp.matrix([[mp.re(getattr(x,name).get(k,0)) for x in row] for row in H])
    grad,hess,rot = {},{},{}
    weights = U*mp.diag(hp)*U.T
    for k in range(start,start+4):
        tangent = matrix("g",k)
        grad[k] = mp.fdot(weights,tangent)
        rot[k] = U.T*tangent*U
        for l in range(start,k+1):
            hess[l,k] = (
                mp.fdot(weights,matrix("h",(l,k)))+
                mp.fsum(dd[i,j]*rot[k][i,j]*rot[l][i,j] for i in range(n) for j in range(n)))
    return Jet(val,grad,hess)


def matrices(model,fields,contact):
    start = len(fields)-6
    q = fields[start:start+4]
    a,b = model.lam,model.kappa
    Y = {}
    for ids,coupling in [((2,0,0),2*a),((2,1,1),2*a),((3,0,1),b)]:
        for triple in set(permutations(ids)):
            Y[triple] = coupling
    K = range(4)
    def mass(i,j):
        return b*model.t if {i,j}=={0,3} else mp.mpf(0)
    def y(i,j,k):
        return Y.get((i,j,k),0)
    G = [[sum(y(i,j,k)*q[k] for k in K)+mass(i,j) for j in K] for i in K]
    F = [sum((G[i][j]+mass(i,j))*q[j]/2 for j in K) for i in K]
    F[2] -= a*model.u**2
    fermion,scalar = [[[Jet(0) for j in range(8)] for i in range(8)] for _ in range(2)]
    for i in K:
        for j in K:
            R = sum(G[k][i].conj()*G[k][j] for k in K)
            B = sum(y(i,j,k)*F[k].conj() for k in K)
            for h,split in ((fermion,False),(scalar,True)):
                rr = R.real()
                if split and i==j:
                    rr -= contact[i]*(model.m.f/model.m.M)**2
                ri = (R*(-mp.j)).real()
                br = B.real() if split else 0
                bi = (B*(-mp.j)).real() if split else 0
                h[i][j],h[i+4][j+4] = rr+br,rr-br
                h[i][j+4],h[i+4][j] = -ri-bi,ri-bi
    return scalar,fermion


def correction(model,fields,contact,Q):
    scalar,fermion = matrices(model,fields,contact)
    # The real embedding doubles each Weyl eigenvalue.
    start = len(fields)-6
    return (trace_kernel(scalar,start,Q)-trace_kernel(fermion,start,Q))/(64*mp.pi**2)
