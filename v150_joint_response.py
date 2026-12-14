"""Couple the visible scalar potential to the V149 messenger mass spurion."""

from copy import copy

import mpmath as mp
import numpy as np

from v145_messenger_matching import messenger_data
from v145_wall_breaking import breaking_certificate, chiral_masses
from v146_supergravity import X, N, TUNE, real
from v147_massive_flavors import hierarchy, transverse
from v147_vacuum_checks import scales
from v148_fixed_vacuum import log_derivatives, longitudinal, response
from v149_corrected_vacuum import Corrected, evaluate
from v150_higgs_response import responses
from v150_soft_flow import COUNTS, GM
from v150_visible_vacuum import background, hessian, potential


HIGGS = [0,1,2,3,49,50,51,52]


def visible(row):
    """Higgs/soft response in TeV units at z=1."""
    v = background(row)
    value = potential(row,v[None,:])[0]
    grad,matrix = hessian(row)
    extra,dv,h = responses(row)
    matrix[np.ix_(HIGGS,HIGGS)] += h[:8,:8]
    grad[HIGGS] += dv[:8]
    if max(abs(grad))>1.e-9:
        raise ValueError("visible tadpoles unresolved")
    return dict(value=real(value+extra),dz=real(dv[8]),h=h,matrix=matrix,
                visible_gradient=max(abs(grad)))


def breaking_inputs(row):
    # Only the active messengers split and enter CW and the winding insertion.
    # The unsplit spectator is retained in the high-energy beta functions.
    counts = row["active"]
    fit = dict(M_GeV=float(row["M"]),messenger_GeV=float(row["messenger"]),
               counts=list(counts),running_counts=list(COUNTS),gm_GeV=GM,
               messenger_chiral_components=messenger_data(counts)[2])
    params = breaking_certificate(fit,kappa=".20")
    return dict(fit=fit,breaking={k:params[k] for k in
        ("f_GeV2","h","kappa","m_over_sqrt_f","X_GeV","bare_mass_GeV")})


def spurion(m,y):
    """First two holomorphic derivatives of log[N/(m0+k X N)]."""
    n = N[0]
    g = mp.matrix(TUNE,1)
    denom = m.bare+m.k*y[X]*y[n]
    g[X] = m.k*y[n]/denom
    g[n] = m.k*y[X]/denom
    h = g*g.T
    h[X,n] -= m.k/denom
    h[n,X] = h[X,n]
    h[n,n] -= 1/y[n]**2
    g *= -1
    g[n] += 1/y[n]
    return g,h


def stationary(m,vis):
    """Solve equal-volume stationarity including the visible tadpole.

    The reference spurion is calibrated to one at the final point. The
    Jacobian of that calibrated equation differs from the fixed-action
    Hessian used for the spectrum.
    """
    y = m.initial()
    eta = mp.mpf("1e12")/m.f**2
    j = mp.mpf(0)
    for _ in range(18):
        s = evaluate(m,y)
        ell,ell2 = spurion(m,y)
        if m.p==0:
            # Fixed compact sector. No global constraints or subtraction.
            data = response(m,y,s)
            force = data["grad"]+eta*vis["dz"]*ell
            if max(map(abs,force))<mp.mpf("1e-53"):
                return m,y,s,m.extra[0][1],mp.mpf(0)
            step = mp.lu_solve(data["hessian"]+eta*vis["dz"]*ell2,force)
            for i in range(TUNE):
                y[i] -= step[i]
            continue
        g,d2 = log_derivatives(m,y,s,1)
        rhs = mp.matrix(TUNE+1,1)
        rhs[:TUNE,0] = s["du"][:TUNE,0]+j*g+eta*vis["dz"]*ell
        rhs[TUNE] = s["k"]
        if max(map(abs,rhs))<mp.mpf("1e-53"):
            frozen = copy(m)
            # Physical potential = exp(k) U + wall exp(k) + bulk exp(k/2) + eta V.
            # j = U + wall + bulk/2 at k=0.
            wall = -s["u"]+2*j+eta*vis["value"]
            bulk = -2*(j+eta*vis["value"])
            frozen.p = mp.mpf(0)
            frozen.extra = [(1,wall),(mp.mpf(".5"),bulk)]
            if abs(frozen.physical(y)+eta*vis["value"])>mp.mpf("1e-48"):
                raise ValueError("continuous cancellation residual")
            return frozen,y,s,wall,bulk
        mat = mp.matrix(TUNE+1)
        mat[:TUNE,:TUNE] = s["curv"][:TUNE,:TUNE]+j*d2+eta*vis["dz"]*ell2
        mat[:TUNE,TUNE],mat[TUNE,:TUNE] = g,g.T
        step = mp.lu_solve(mat,rhs)
        for i in range(TUNE):
            y[i] -= step[i]
        j -= step[TUNE]
    raise ValueError("coupled stationary solve failed")


def fit_spurion(row,vis,sector=None):
    inputs = breaking_inputs(row)
    params = inputs["breaking"]
    for _ in range(6):
        m,y,s,wall,bulk = stationary(Corrected(inputs,wall=sector),vis)
        mass,gm,spin = scales(m,y,s)
        ratio = real(row["messenger"])/mass
        gauge = real(GM)/gm
        if max(abs(ratio-1),abs(gauge-1))<real("1e-12"):
            err = max(abs(real(v)+48-spin) for v in row["err"][:3])
            if err>real("1e-7"):
                raise ValueError("shifted visible gauge action outside tolerance")
            return m,y,s,wall,bulk,err
        params["bare_mass_GeV"] = float(real(params["bare_mass_GeV"])*ratio)
        params["f_GeV2"] = float(m.f*gauge*ratio)
    raise ValueError("messenger matching failed")


def mass_blocks(m,y,s,vis,sign):
    """Return the coupled hidden block and its visible mixing in TeV²."""
    cp = s if sign==1 else evaluate(m,y,-1)
    data = response(m,y,cp,sign)
    ell,ell2 = spurion(m,y)
    slot = 8 if sign==1 else 9
    eta = mp.mpf("1e12")/m.f**2
    update = sign*vis["dz"]*(ell2+ell*ell.T)+real(vis["h"][slot,slot])*ell*ell.T
    data["hessian"] += eta*update
    hidden = longitudinal(m,y,data)/10**6
    dz = (1000/(mp.sqrt(2)*m.planck))*m.frame(y).T*ell
    mix = dz*mp.matrix([real(v) for v in vis["h"][slot,:8]]).T
    transverse_m2 = []
    for i in range(2):
        for baryon in (False,True):
            value = transverse(m,y,s,i,baryon,1,sign)+data["transverse_shift"]
            transverse_m2.extend([value/10**6]*(2 if baryon else (i+2)**2-1))
    return hidden,mix,transverse_m2


def joint(row,sector=None):
    with mp.workdps(92):
        vis = visible(row)
        m,y,s,wall,bulk,err = fit_spurion(row,vis,sector)
        hidden = []
        correction = mp.matrix(8)
        for sign in (1,-1):
            mat,mix,extra = mass_blocks(m,y,s,vis,sign)
            hidden.extend(mp.eigsy(mat,eigvals_only=True))
            hidden.extend(extra)
            # Sylvester inertia via congruence, not a list of pole masses.
            correction += mix.T*mp.inverse(mat)*mix
        schur = vis["matrix"].copy()
        schur[np.ix_(HIGGS,HIGGS)] -= np.array(correction.tolist(),float)
        schur_eig = np.linalg.eigvalsh(schur)
        tol = 1.e-8
        signs = [int(sum(schur_eig>tol)),int(sum(abs(schur_eig)<=tol)),int(sum(schur_eig< -tol))]
        rows = hierarchy(m,y,s)
        if (len(hidden)!=64 or min(hidden)<=0 or signs!=[95,3,0]
                or min(q["quark_over_YM"] for q in rows)<10 or max(q["quark_over_M"] for q in rows)>=1):
            raise ValueError("failed stability or hidden domain test")
        energy = m.f**2*m.physical(y)+vis["value"]*10**12
        if sector is not None and abs(energy)<mp.mpf("1e30"):
            raise ValueError("unexpected compact cancellation")
        if min(chiral_masses(abs(y[X]),m.h,m.m,-1))<=0 or GM>=row["messenger"]:
            raise ValueError("heavy zero-background threshold failed")
        return dict(hidden_positive=len(hidden),schur_positive_zero_negative=signs,
                    fixed_sector=sector,
                    energy_GeV4=energy if sector is not None else None,
                    total_positive_zero_negative=[len(hidden)+signs[0],signs[1],signs[2]],
                    first_positive_schur_mass_GeV=1000*np.sqrt(schur_eig[3]),
                    hidden_block_min_mass_GeV=1000*mp.sqrt(min(hidden)),
                    schur_correction_norm_TeV2=mp.norm(correction),
                    visible_gradient_TeV3=vis["visible_gradient"],visible_energy_TeV4=vis["value"],
                    coupled_gauge_residual=err,active_winding_index=m.index,
                    active_chiral_components=m.nmess,wall=wall,bulk=bulk,
                    winding_GeV4=mp.exp(s["k"])*s["winding"]*m.f**2,
                    f_GeV2=m.f,bare_mass_GeV=m.bare*mp.sqrt(m.f),X_GeV=y[X]*mp.sqrt(m.f),
                    AB_min_rigid_squared_GeV2=m.f*min(chiral_masses(abs(y[X]),m.h,m.m,-1)),
                    messenger_fractional_split=real(GM)/row["messenger"],
                    hidden_hierarchy=rows,hidden_coordinates=list(y))
