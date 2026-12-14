"""Independent matrix inversion and unexpanded determinant checks."""

import mpmath as mp

from test_v147_wall_geometry import example
from v146_supergravity import D2, N, P, TUNE, X, derivatives
from v147_wall_geometry import WallModel, QuarkThreshold, solve
from v147_massive_flavors import quadratic, transverse


def raw_energy(m,y,t,i,baryon,ratio):
    # Replace the last parameter row by a complex transverse coordinate.
    # Explicitly invert the whole Hermitian metric, including the pulled
    # back metric of the massive partner, without using the wall frame.
    d = TUNE
    p = P[0]
    j = m.site
    value,grad,_ = quadratic(m,y,i,baryon,ratio)
    w,dw,_,_ = derivatives(m.terms,y)
    w += value*t*t/2
    dw = mp.matrix([dw[q]+grad[q]*t*t/2 for q in range(d)]+[value*t])
    partner = (ratio*m.v[1]/(m.M*y[p]))**2 if baryon and i==1 else mp.mpf(0)
    z = 1+partner
    r,k = m.logs(y,mp.sqrt(z)*t)
    dc = mp.matrix([m.weights[q]*y[q] for q in range(d)]+[z*mp.conj(t)])
    dc[p] -= partner*abs(t)**2/y[p]
    h = mp.diag(m.weights[:d]+[z])
    h[p,p] += partner*abs(t)**2/y[p]**2
    h[p,d] = -partner*t/y[p]
    h[d,p] = mp.conj(h[p,d])
    metric = h/r[j]
    dk = mp.matrix(d+1,1)
    for index in range(2):
        v = -dc if index==j else mp.matrix(d+1,1)
        v[index] += 1/m.lengths[index]
        metric += v*v.H/r[index]**2
        dk -= v/r[index]
        dk[index] += m.slopes[index]/m.lengths[index]
    f = dw+w*dk
    norm = mp.re((f.H*mp.lu_solve(metric,f))[0])
    return mp.exp(k)*(norm-3*abs(w)**2+r[j]*(m.loop(y[X],y[N[0]])-m.cw0))


def test_all_transverse_hessians_including_partner_pullback():
    with mp.workdps(85):
        data = example()
        m = WallModel(data)
        y,state,_,_ = solve(m,digits=52)
        for threshold in (False,True):
            if threshold:
                m = QuarkThreshold(data)
                y,state,_,_ = solve(m,digits=52,initial=m.from_tree(y))
            for i,baryon,ratio in ((0,False,0),(0,True,0),(1,False,0),(1,True,0),(1,True,1)):
                for sign,unit in ((1,1),(-1,mp.j)):
                    exact = transverse(m,y,state,i,baryon,ratio,sign)
                    step = mp.mpf("1e-25")
                    def direct(t):
                        return raw_energy(m,y,t*unit,i,baryon,ratio)
                    hess = (direct(step)+direct(-step)-2*direct(0))/step**2
                    kinetic = (1+quadratic(m,y,i,baryon,ratio)[2])/state["logs"][m.site]
                    assert mp.almosteq(hess*(m.f/m.planck)**2/(2*kinetic),exact,
                                       rel_eps=mp.mpf("1e-24"))


def test_holomorphic_coefficients_against_determinant_and_constraint():
    with mp.workdps(80):
        data = example()
        m = WallModel(data)
        y,_,_,_ = solve(m,digits=47)
        for threshold in (False,True):
            if threshold:
                m = QuarkThreshold(data)
                y = m.from_tree(y)
            for i in range(2):
                n = i+2
                d = D2+i
                rho = m.rho(y,i)
                # Apply the driver map to the two split diagonal entries.
                # Choose the nth root analytically even for negative masses.
                def superpotential(t):
                    entries = []
                    for j in range(n):
                        trial = y.copy()
                        if j<2:
                            trial[d] += (-1)**j*t*mp.sqrt(mp.mpf(n)/2)
                        entries.append(m.driver(trial,i)[0]/mp.sqrt(n))
                    base = m.driver(y,i)[0]/mp.sqrt(n)
                    return m.c[i]*(n*rho*base*(mp.fprod(entries)/base**n)**(mp.mpf(1)/n)
                                   -sum(entries))
                value,grad,_ = quadratic(m,y,i,False,0)
                assert mp.almosteq(mp.diff(superpotential,0,2),value)
                for j in (d,0,1,5,8):
                    direction = lambda t:quadratic(m,y[:j]+[y[j]+t]+y[j+1:],i,False,0)[0]
                    assert mp.almosteq(mp.diff(direction,0),grad[j])
                # Eliminate the baryon on the constraint via the Hessian
                # Schur complement before adding any partner exchange.
                if not threshold or i==1:
                    def branch(b):
                        return mp.sqrt(n)*m.c[i]*m.driver(y,i)[0]*(rho**n+b*b/2)**(mp.mpf(1)/n)
                    bmix = m.c[i]*(m.v[1]/m.M if i==1 else 1)
                    assert mp.almosteq(-bmix**2/mp.diff(branch,0,2),quadratic(m,y,i,True,0)[0])
