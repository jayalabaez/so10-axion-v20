"""Local visible plus singlet vacuum in the frozen V153 chart. TeV units."""

from math import hypot, log, pi, sqrt

import mpmath as mp
import numpy as np
from scipy.optimize import root

import v150_higgs_response as higgs
import v150_visible_vacuum as tree
from v150_joint_response import HIGGS
from v150_soft_flow import VEV, PIVOT
from v154_higgs_portal import threshold


def x_response(m,lam,vev):
    """Restore X derivatives of the matched threshold after eliminating B.

    Here vev is in GeV. Spectral projectors avoid subtracting nearly equal
    double-precision values of the two stationary points.
    """
    with mp.workdps(55):
        e = m.original
        h,b,f = e.h,e.m,e.f
        def delta(r):
            def term(sign):
                a,d = b*b+h*h*r*r+sign*h,b*b
                off = -h*b*r
                gap = mp.sqrt((a-d)**2+4*off**2)
                total = 0
                for j in (1,-1):
                    value = (a+d+j*gap)/2
                    aa = (1+j*(a-d)/gap)/2
                    v2 = h*h*r*r*aa+b*b*(1-aa)-2*h*r*b*j*off/gap
                    total += (value*aa+v2)*(mp.log(value/(b*b))-1)
                return total
            return lam**2*f*(term(1)+term(-1)-2*term(0))/(32*mp.pi**2)
        coeff = vev**2/f**2
        def potential(r):
            return e.origin(r)+coeff*delta(r)
        r = e.false
        new = r-mp.diff(potential,r)/mp.diff(potential,r,2)
        even = f*mp.diff(potential,new,2)/2
        def imag(i):
            radius = mp.sqrt(new**2+i**2)
            mass = mp.sqrt((e.b-e.k*new)**2+e.k**2*i**2)
            return e.weight(radius,mass)+coeff*delta(radius)
        odd = f*mp.diff(imag,0,2)/2
        schur = (mp.diff(delta,new)*vev)**2/(f*even)
        if min(even,odd)<=0 or abs(mp.diff(potential,new))>mp.mpf("1e-40"):
            raise ValueError("X stationarity or curvature failed")
        return dict(threshold_GeV2=delta(new),shift_X_GeV=-(new-r)*mp.sqrt(f),
                    even_GeV2=even,odd_GeV2=odd,schur_norm_GeV2=schur,
                    threshold_change_GeV2=delta(new)-delta(r))


def visible_row(fit,loop):
    x = np.r_[fit["gauge_actions"],fit["third_family_yukawas"],
              fit["soft_masses_squared_TeV2"],fit["A_TeV"],fit["B_TeV"]]
    return dict(x=x,ew=dict(mu=fit["mu_TeV"],b=fit["b_TeV2"],
                            tan_beta=fit["tan_beta"]),loop=loop)


def top_block(row,u,d,mu,second=True):
    """V150 determinant centered at arbitrary u,d with two extra mu coordinates."""
    if not row["loop"]:
        return np.zeros(10),np.zeros((10,10))
    *_,up,down = tree.gauge_vevs(row)
    shift = np.zeros(10)
    shift[1:3] = sqrt(2)*np.array([u-up,d-down])
    def matrices(p):
        point = dict(row,ew=dict(row["ew"],mu=mu+p[8]+1j*p[9]))
        return higgs.matrices(point,shift+np.r_[p[:8],0.,0.])
    center = matrices(np.zeros(10))
    axes = np.eye(10)
    ids = range(10) if second else (1,2,8)
    up = {i:matrices(axes[i]) for i in ids}
    down = {i:matrices(-axes[i]) for i in ids}
    grad,hess = np.zeros(10),np.zeros((10,10))
    for slot,n in enumerate((1,-2)):
        e,v = np.linalg.eigh(center[slot])
        if min(e)<=0:
            raise ValueError("negative stop or top mass")
        q2 = (PIVOT/1000)**2
        pref = 3*n/(32*pi**2)
        fp = 2*e*(np.log(e/q2)-1)
        def rotate(a):
            return v.conj().T@a@v
        first = {}
        for i in ids:
            first[i] = rotate((up[i][slot]-down[i][slot])/2)
            grad[i] += pref*(fp@np.diag(first[i]).real)
        if not second:
            continue
        divided = np.zeros((len(e),len(e)))
        for a,b in np.ndindex(divided.shape):
            divided[a,b] = (2*log(e[a]/q2) if e[a]==e[b]
                            else (fp[a]-fp[b])/(e[a]-e[b]))
        for i in ids:
            for j in range(i+1):
                cross = (up[i][slot]+down[i][slot]-2*center[slot] if i==j else
                         matrices(axes[i]+axes[j])[slot]-up[i][slot]-up[j][slot]+center[slot])
                hess[i,j] += pref*(fp@np.diag(rotate(cross)).real
                                    +np.sum(divided*first[i]*first[j].T).real)
                hess[j,i] = hess[i,j]
    return grad,hess


def expanded_tree(row,u,d,mu,b,delta):
    """Exploit homogeneity to evaluate the V150 polynomial at the shifted VEV."""
    scale = hypot(u,d)/VEV
    x = row["x"].copy()
    x[11:13] += delta
    x[6:18] /= scale**2
    x[18:21] /= scale
    point = dict(x=x,ew=dict(mu=mu/scale,b=b/scale**2,tan_beta=u/d))
    grad,hess = tree.hessian(point)
    return grad*scale**3,hess*scale**2


def vacuum(m,fit,coupling,loop=True,log_scale=1.):
    """Eliminate B exactly, solve the real tadpoles and check both CP blocks."""
    row = visible_row(fit,loop)
    gy,g2,_,up,down = tree.gauge_vevs(row)
    hu,hd = row["x"][11:13]
    mu,b = fit["mu_TeV"],fit["b_TeV2"]
    f = m.f/1.e6
    mass = m.m*sqrt(f)
    hx = -m.h*sqrt(f)*m.landmarks["false_r"]
    lam = coupling
    delta = threshold(m,lam)/1.e6
    # Illustrative visible soft logarithm, evaluated at fixed pivot masses.
    ell = log_scale*log((PIVOT/fit["messenger_GeV"])**2)/(8*pi*pi)
    tad_c = ell*lam*b
    tad_a = ell*lam*mu*(hu+hd)
    b_eff = b-lam*tad_c
    even = mass**2+m.h*f
    def equations(y):
        u,d,scaled = y
        a = scaled/even
        eff = mu+lam*a
        top,_ = top_block(row,u,d,eff,False)
        gauge = (gy+g2)*(u*u-d*d)/4
        return np.array([(hu+delta+eff**2+gauge)*u-b_eff*d+top[1]/sqrt(2),
                         (hd+delta+eff**2-gauge)*d-b_eff*u+top[2]/sqrt(2),
                         scaled+.5*m.h**2*a**3+tad_a+lam*(eff*(u*u+d*d)+top[8]/2)])
    sol = root(equations,[up,down,-tad_a],tol=1.e-11)
    u,d,scaled = sol.x
    a = scaled/even
    eff = mu+lam*a
    singlet_b = (lam*u*d-hx*a-tad_c)/mass
    if not (max(abs(equations(sol.x)))<1.e-10 and u>d>0 and abs(u/up-1)<.1):
        raise ValueError("no nearby broken stationary point")
    grad,visible = expanded_tree(row,u,d,eff,b_eff,delta)
    g,k = top_block(row,u,d,eff)
    grad[HIGGS] += g[:8]
    visible[np.ix_(HIGGS,HIGGS)] += k[:8,:8]
    mix = np.zeros((98,2))
    mix[1:3,0] = 2*lam*eff*np.array([u,d])
    mix[HIGGS] += k[:8,8:]*(lam/sqrt(2))
    heavy = np.diag([even+1.5*m.h**2*a*a,mass**2-m.h*f+.5*m.h**2*a*a])
    heavy += np.eye(2)*lam**2*(u*u+d*d)+k[8:,8:]*(lam**2/2)
    correction = mix@np.linalg.solve(heavy,mix.T)
    eig = np.linalg.eigvalsh(visible-correction)
    tol = 1.e-8
    signs = [int(sum(eig>tol))+4,int(sum(abs(eig)<=tol)),int(sum(eig< -tol))]
    if (signs!=[99,3,0] or min(np.linalg.eigvalsh(heavy))<=0 or
            max(abs(grad))>1.e-8 or mass<=0):
        raise ArithmeticError("portal stability check failed")
    return dict(coupling=lam,top_loop=loop,log_scale=log_scale,
                threshold_GeV2=delta*1.e6,linear_A_GeV3=(tad_a+hx*tad_c)*1.e9,
                linear_B_GeV3=mass*tad_c*1.e9,remaining_linear_A_GeV3=tad_a*1.e9,
                A_GeV=a*1000,B_GeV=singlet_b*1000,mu_shift_GeV=lam*a*1000,
                v_GeV=1000*hypot(u,d),tan_beta=u/d,
                first_schur_GeV=1000*sqrt(eig[3]),inertia=signs,
                schur_norm_GeV2=np.linalg.norm(correction)*1.e6,
                largest_zero_GeV2=max(abs(eig[:3]))*1.e6,
                residual_TeV3=max(max(abs(grad)),max(abs(equations(sol.x)))))
