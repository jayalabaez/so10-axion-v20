"""Independent directional checks in field coordinates at the tuned point."""

import json
import mpmath as mp

from v146_supergravity import Model,TUNE,X,N,CHARGES,POWERS,D2,derivatives
from v146_minkowski import solve,evaluate,mass_matrix,transverse_block
from susy_v145_radiative_wall_and_breaking_audit import OUT_JSON


def test_lightest_modes_against_direct_complex_potential():
    data = json.loads(OUT_JSON.read_text(encoding="utf8"))["solution"]
    with mp.workdps(90):
        m = Model(data,1)
        y,state,_,_ = solve(m,digits=50)
        for sign,unit in ((1,1),(-1,mp.j)):
            derivative = evaluate(m,y,sign)
            mat = mass_matrix(m,derivative,derivative["curv"][:TUNE,:TUNE],state["g"][:TUNE])
            values,basis = mp.eigsy(mat)
            # In particular test the softest wall/modulus mixture, for
            # which the individual terms are many orders of magnitude larger.
            for j in (0,1,4,16):
                change = [unit*basis[i,j]/mp.sqrt(2*state["g"][i]) for i in range(TUNE)]+[0]
                def energy(t):
                    return m.energy([v+t*dx for v,dx in zip(y,change,strict=True)])
                estimate = mp.diff(energy,0,2)*(m.f/m.planck)**2
                assert mp.almosteq(estimate,values[j],rel_eps=mp.mpf("1e-45"))


def displaced_energy(m,y,sector,baryon,t,j):
    # Solve the quantum constraint away from zero, using diag(1,-1)/sqrt(2)
    # for a traceless meson or B=Btilde=t/sqrt(2) for a baryon.
    n = sector+2
    idx = D2+sector
    rho = m.rho(y,sector)
    power = 0 if baryon else n-2
    def residual(a):
        return a**n-t*t*a**power/2-rho**n
    a = mp.findroot(residual,rho)
    jac = n*a**(n-1)-power*t*t*a**(power-1)/2
    k,dk,_,inv = m.geometry(y)
    w,d,_,_ = derivatives(m.terms,y)
    coeff = m.c[sector]*mp.sqrt(n)
    b = m.c[sector]*(m.v[1]/m.mediator if baryon and sector else 1)
    w += coeff*y[idx]*(a-rho)+b*j*t
    d[idx] += coeff*(a-rho)
    common = coeff*y[idx]*(n*rho**(n-1)/jac-1)*rho/n
    for i,q in enumerate(CHARGES[sector]):
        d[i] += common*q
    for i,p in POWERS[sector].items():
        d[i] += common*p/y[i]
    g = (m.v[sector]/m.planck)**2
    k += g*abs(t)**2+abs(j)**2
    ft = coeff*y[idx]*t*a**power/jac+b*j+g*mp.conj(t)*w
    fj = b*t+mp.conj(j)*w
    result = sum(inv[i]*abs(d[i]+dk[i]*w)**2 for i in range(TUNE))
    return mp.exp(k)*(result+abs(ft)**2/g+abs(fj)**2-3*abs(w)**2
                      +m.loop(y[X],y[N[0]])-m.cw0)


def test_all_transverse_quadratic_forms_on_exact_constraint():
    data = json.loads(OUT_JSON.read_text(encoding="utf8"))["solution"]
    with mp.workdps(85):
        m = Model(data,1)
        y,state,_,_ = solve(m,digits=45)
        for sector in (0,1):
            for baryon in (False,True):
                for sign,unit in ((1,1),(-1,mp.j)):
                    block,g = transverse_block(m,y,state,sector,baryon,sign)
                    for direction in ((1,0),(0,1),(1,1)):
                        a,b = direction[0],direction[1]*mp.sqrt(g[0])
                        def path(t):
                            return displaced_energy(m,y,sector,baryon,t*a*unit,t*b*unit)
                        vec = mp.matrix([a,b])
                        expected = mp.exp(state["k"])*(vec.T*block*vec)[0]
                        # A small explicit step also resolves the quadratic
                        # term inside the implicit determinant solve.
                        step = mp.mpf("1e-23")
                        actual = (path(step)+path(-step)-2*path(0))/step**2
                        assert mp.almosteq(actual,expected,rel_eps=mp.mpf("1e-25"))
