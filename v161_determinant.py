"""One-loop differences under a nonlinear change in the Dirac mass."""

from itertools import combinations

import mpmath as mp
from scipy.optimize import brentq

from v160_visible import real,spectrum
from v161_orbit import Rotation,project


def right(p,mismatch=0):
    # Complement the doublet pattern with a singlet pattern.
    return p["b"]*mp.eye(3)+(p["a"]-p["b"]+mismatch)*project()


def difference(p,rot,R,z,c=1):
    """Change at fixed background from the parity-block texture c=0."""
    zero,live = [spectrum(m,p["L"],R,z) for m in (rot.initial,rot.mass(c))]
    diff = [u-v for u,v in zip(live["energy"],zero["energy"])]
    st4 = live["st4"]-zero["st4"]
    if (abs(live["st2"]-zero["st2"])>mp.mpf("1e-82")
            or abs(diff[2]-diff[0]+st4*mp.log(4)/(32*mp.pi**2))>mp.mpf("1e-78")):
        raise ArithmeticError("trace or scale mismatch")
    return dict(st4=st4,finite=diff,minimum_scalar_GeV=live["minimum"])


def ratio_minus_one(x,p,weights,z):
    """Relative determinant of the two scalar blocks at Euclidean k²=x."""
    a,b,m = p["a"],p["b"],p["masses"]
    den = [(x+a+t*t)*(x+b+t*t)-(z*t)**2 for t in m]
    return (a-b)**2*sum(weights[i]*weights[j]*(m[i]-m[j])**2*
             ((m[i]+m[j])**2-z*z)/(den[i]*den[j]) for i,j in combinations(range(3),2))


def integral(p,weights,z,order=48):
    """The chiral pair is complex. No factor 1/2 in the Euclidean determinant."""
    a = p["a"]
    # x=a*t/(1-t). The integrand is smooth at both endpoints.
    nodes,ws = mp.gauss_quadrature(order,"legendre01")
    def term(t):
        x = a*t/(1-t)
        return x*mp.log1p(ratio_minus_one(x,p,weights,z))*a/(1-t)**2
    return mp.fdot(ws,[term(t) for t in nodes])/(16*mp.pi**2)


def matched(p,rot,z,c=1):
    r = difference(p,rot,right(p),z,c)
    val = integral(p,rot.weights(c),z,24)
    if abs(r["st4"])>mp.mpf("1e-78") or abs(val-r["finite"][1])>mp.mpf("1e-76"):
        raise ArithmeticError("finite determinant mismatch")
    return dict(c=c,z_GeV=z,euclidean=val,**r)


def tolerance(p,rot,target):
    """Find the first positive z for which the orientation term is -target."""
    R = right(p)
    def f(z_eV):
        z = real(z_eV)*mp.mpf("1e-9")
        return float(1+difference(p,rot,R,z)["finite"][1]/target)
    root = brentq(f,0,100.,xtol=1.e-13)
    sample = real("1e-10")*p["a"]
    plus,minus = [difference(p,rot,right(p,s),0) for s in (sample,-sample)]
    slope = (plus["finite"][1]-minus["finite"][1])/(2*sample)
    frac = target/(abs(slope)*p["a"])
    return dict(z_limit_eV=root,relative_z_limit=real(root)*mp.mpf("1e-9")/p["z"],
                probe_relative_R=sample/p["a"],probe_shift=plus["finite"][1],
                finite_slope_GeV2=slope,local_relative_R_for_one_reference=frac)


def audit(p,target):
    rows = []
    a,b = p["a"],p["b"]
    for j in range(3):
        rot = Rotation(p,j)
        unmodified = difference(p,rot,mp.matrix(3),p["z"])
        H = p["endpoint"]**2
        expected = 4*(b-a)*(mp.re(H[2,2])-p["masses"][j]**2)
        if abs(unmodified["st4"]-expected)>mp.mpf("1e-78"):
            raise ArithmeticError("single projector identity")
        paired = matched(p,rot,0)
        mixed = matched(p,rot,p["z"])
        rows.append(dict(tau_state=j+1,unmodified=unmodified,paired=paired,with_mu=mixed))
    rot = Rotation(p,2)
    if max(abs(row["paired"]["euclidean"]-rows[0]["paired"]["euclidean"]) for row in rows)>mp.mpf("1e-78"):
        raise ArithmeticError("initial label dependence")
    var = sum(rot.weights(1)[i]*rot.weights(1)[j]*(p["masses"][i]**2-p["masses"][j]**2)**2
              for i,j in combinations(range(3),2))
    bound = (a-b)**2*var/(96*mp.pi**2*b**2)
    # The variance about the mean is at most the second moment about
    # the midpoint of the squared-mass interval, for any probability row.
    span = max(p["masses"])**2-min(p["masses"])**2
    uniform = (a-b)**2*span**2/(384*mp.pi**2*b**2)
    finite = rows[2]["paired"]["euclidean"]
    if not 0<finite<bound<=uniform<target:
        raise ArithmeticError("aligned sensitivity bound failed")
    samples = [matched(p,rot,0,mp.mpf(i)/8) for i in range(1,8)]
    if any(not 0<t["euclidean"]<=uniform for t in samples):
        raise ArithmeticError("all-angle bound failed")
    return dict(cases=rows,samples=samples,variance_GeV4=var,upper_bound_GeV4=bound,
                all_angle_bound_GeV4=uniform,
                fraction=finite/target,with_mu_fraction=abs(rows[2]["with_mu"]["euclidean"])/target,
                tolerance=tolerance(p,rot,target),left_squared=[a,a,b],right_squared=[b,b,a])
