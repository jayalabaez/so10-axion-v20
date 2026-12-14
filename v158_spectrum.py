"""Coupled curvature and energy tests with V150 vacuum terms held fixed."""

import mpmath as mp

from v146_supergravity import P,TUNE,X,derivatives
from v147_massive_flavors import quadratic
from v158_vacuum import DIM,LABELS,Model


RATIO = .001
TREE = .5
DEFAULT = (-1+TREE**2,-1,-1,-1)
BRANCHES = ("mixed","plus","minus")


def transverse(model,y,contact):
    """Insert each quadratic spectator deformation in the full energy.

    h is the heavy partner contribution to the pullback. The derivatives
    with respect to r, w, and w_p include the frozen volume terms and KK loop.
    """
    m = model.m
    point = list(y[:TUNE])+[m.fixed]
    probe = model.energy(y,contact,probe=True).g
    dw = probe[DIM]
    dg = [probe[DIM+1+i] for i in range(TUNE)]+[0]
    dr = probe[DIM+1+TUNE]
    p = P[0]
    grad = derivatives(m.terms,point)[1]
    alpha = m.lengths[0]*grad[0]
    tp = grad[p]/m.weights[p]+y[p]*alpha
    r,other = m.logs(point)[0]
    r -= sum(x*x/(m.planck**2) for x in y[TUNE:])
    r -= sum(k*x*x for k,x in zip(contact,y[TUNE:]))*(m.a*y[X]/m.M)**2
    r -= model.heavy_current(m.f*y[X]**2)[0]/m.planck**2
    masses = []
    for i in range(2):
        for baryon in (False,True):
            mass,gradient,h = quadratic(m,point,i,baryon,1)
            z = 1+h
            for sign in (1,-1):
                coeff = -dr*z+sign*(dw*mass+mp.fdot(dg,gradient))/2
                connection = (2*sign*tp*mass/y[p]-(tp/y[p])**2)*h/z
                coeff += ((mass+sign*z*alpha)**2/z+connection)/other
                m2 = (m.f/m.planck)**2*coeff*r/z
                masses.extend([m2]*(2 if baryon else (i+2)**2-1))
    if len(masses)!=30:
        raise ArithmeticError("lost transverse mode")
    return masses


def spectrum(model,y,contact,real):
    metric = model.metric(y,contact)
    inverse = mp.inverse(mp.cholesky(metric))
    masses = transverse(model,y,contact)
    transverse_min = min(masses)
    blocks = []
    for axis,jet in [(1,real),(mp.j,model.energy(y,contact,mp.j))]:
        g,H = jet.blocks(DIM)
        if max(map(abs,g))>mp.mpf("1e-59"):
            raise ArithmeticError("CP stationarity lost")
        A = inverse*H*inverse.T*(model.m.f/model.m.planck)**2/2
        ev = list(mp.eigsy(A,eigvals_only=True))
        masses.extend(ev)
        blocks.append(ev)
    if len(masses)!=76 or min(masses)<=0:
        raise ArithmeticError("unexpected instability")
    return dict(positive=len(masses),lightest_GeV=mp.sqrt(min(masses)),
                transverse_min_GeV=mp.sqrt(transverse_min),
                cp_low_GeV=[[mp.sqrt(z) for z in row[:8]] for row in blocks])


def run(model,contact,branch,Q):
    model.Q = Q
    y,energy = model.stationary(contact,branch)
    eig = spectrum(model,y,contact,energy)
    return dict(branch=branch,contact=contact,scale_GeV=Q,heavy_ratio=model.heavy_ratio,
                energy_GeV4=energy.v*model.m.f**2,
                vevs_GeV=dict(zip(LABELS,y[TUNE:],strict=True)),
                X_change_GeV=(y[X]-model.y[X])*mp.sqrt(model.m.f),
                **eig)


def audit(parent):
    with mp.workdps(98):
        m = Model()
        bath = mp.mpf(str(parent["consistency"]["radiation_at_TR_GeV4"]))
        cases = []
        for label,contact,Q in (("before_light_loop",DEFAULT,None),("central",DEFAULT,10000),
                                ("lower_Q",DEFAULT,5000),("higher_Q",DEFAULT,20000),
                                ("universal",(-1,)*4,10000),
                                ("swapped",(-1,DEFAULT[0],-1,-1),10000),
                                ("zero_base",(TREE**2,0,0,0),10000)):
            m.heavy_ratio = mp.mpf("0") if label=="universal" else mp.mpf(str(RATIO))
            rows = [run(m,contact,b,Q) for b in BRANCHES]
            gap = min(r["energy_GeV4"] for r in rows[1:])-rows[0]["energy_GeV4"]
            cases.append(dict(label=label,branches=rows,gap_GeV4=gap,
                              mixed_over_radiation=rows[0]["energy_GeV4"]/bath))
        benchmark = cases[1]["branches"][0]
        scan = [benchmark]
        for ratio in (".005",".010",".012",".1","1"):
            m.heavy_ratio = mp.mpf(ratio)
            scan.append(run(m,DEFAULT,"mixed",10000))
        return dict(cases=cases,central=benchmark,high_control=scan[-1],mass_scan=scan,
                    X_GeV=m.y[X]*mp.sqrt(m.m.f),M_GeV=m.m.M,f_GeV2=m.m.f,
                    gravity_scale_GeV=m.m.planck,wall=m.wall,bulk=m.bulk,
                    radiation_GeV4=bath,plateau_GeV4=parent["inflation"]["V0_GeV4"],
                    u_GeV=m.u,eta=m.eta,lam=m.lam,kappa=m.kappa)
