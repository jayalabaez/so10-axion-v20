"""V157. Freeze V150's volume coefficients and add heavy constrained wall currents."""

from copy import copy

import mpmath as mp

import susy_v150_visible_and_hidden_stability_audit as ref
import v150_joint_response as coupled
from v146_supergravity import N, TUNE, X
from v148_fixed_vacuum import response
from v149_corrected_vacuum import Corrected, evaluate


class Extended(Corrected):
    """Inherit the fitted branch, including the V149 nonlocal winding insertion."""
    def __init__(self,base,offset,kinetic=0):
        self.__dict__.update(vars(base))
        if self.site!=0 or any(self.slopes) or self.p!=0 or len(self.extra)!=2:
            raise ValueError("need the frozen V150 two-volume point")
        self.offset = tuple(offset)
        self.weights = copy(base.weights)
        self.weights[X] *= 1+kinetic

    def logs(self,y,extra=0):
        r,_ = super().logs(y,extra)
        r = [a-b for a,b in zip(r,self.offset,strict=True)]
        if min(r)<=0:
            raise ValueError("outside log cone")
        return r,-mp.log(r[0]*r[1])


def slopes(m,y,s):
    """Derivative wrt the positive amounts removed from the logarithm arguments."""
    r,b = s["logs"]
    j = s["u"]+m.extra[0][1]+m.extra[1][1]/2
    out = []
    for i,u in enumerate((r,b)):
        direct = 2*s["residual"][i]*s["a"][i]
        # s.scalar already includes d(winding)/dr. The other log enters
        # that diagram only through its inverse prefactor.
        direct += s["scalar"] if i==0 else -s["winding"]/b
        out.append(j/u-direct)
    for i,analytic in enumerate(out):
        def energy(x):
            return Extended(m,[(i==j)*x for j in range(2)]).physical(y)
        if abs(mp.diff(energy,0)-analytic)>mp.mpf("1e-50"):
            raise ArithmeticError("current response failed the envelope check")
    return out


def relax(m,y,vis,offset):
    """Vary 17 real fields, keeping the visible vacuum at its reference values.

    Retain the visible tadpole as a linear term in log(z/z_ref).
    """
    ext = Extended(m,offset)
    z = list(y)
    eta = mp.mpf("1e12")/m.f**2
    def spurion(q):
        return q[N[0]]/(m.bare+m.k*q[N[0]]*q[X])
    for _ in range(12):
        s = evaluate(ext,z)
        derivatives = response(ext,z,s)
        ell,d2 = coupled.spurion(ext,z)
        force = derivatives["grad"]+eta*vis["dz"]*ell
        if max(map(abs,force))<mp.mpf("1e-48"):
            break
        step = mp.lu_solve(derivatives["hessian"]+eta*vis["dz"]*d2,force)
        for j in range(TUNE):
            z[j] -= step[j]
    else:
        raise ArithmeticError("wall solve failed")
    log_ratio = mp.log(spurion(z)/spurion(y))
    shift = (ext.physical(z)-m.physical(y))*m.f**2+10**12*vis["dz"]*log_ratio
    # Check the two CP blocks at the fixed visible point. The visible
    # contribution is linear in log z, hence no outer product of gradients.
    eigen = []
    for sign in (1,-1):
        cp = s if sign==1 else evaluate(ext,z,sign)
        block = response(ext,z,cp,sign)
        block["hessian"] += sign*eta*vis["dz"]*d2
        h = coupled.longitudinal(ext,z,block)
        eigen.extend(mp.eigsy(h,eigvals_only=True))
        for i in range(2):
            for baryon in (False,True):
                value = coupled.transverse(ext,z,s,i,baryon,1,sign)+block["transverse_shift"]
                eigen.extend([value]*(2 if baryon else (i+2)**2-1))
    if len(eigen)!=64 or min(eigen)<=0:
        raise ArithmeticError("retained hidden stability changed")
    return dict(shift_GeV4=shift,k=s["k"],visible_log_change=log_ratio,
                positive=len(eigen),minimum_mass_GeV=mp.sqrt(min(eigen)))


def currents(parent):
    with mp.workdps(92):
        radiation = mp.mpf(str(parent["consistency"]["radiation_at_TR_GeV4"]))
        u = mp.mpf(str(parent["flavor"]["breaking_GeV"]))
        row = ref.soft.fit(ref.inputs()["refitted_inputs"]["fit"],loop=True)
        vis = coupled.visible(row)
        m,y,s,wall,bulk,_ = coupled.fit_spurion(row,vis)
        if abs(m.physical(y)*m.f**2+10**12*vis["value"])>mp.mpf("1e-10"):
            raise ArithmeticError("missing calibrated V150 zero")
        dc = 2*(u/m.planck)**2
        ds = 2*(m.M/m.planck)**2
        derivatives = slopes(m,y,s)
        heavy = relax(m,y,vis,[ds,0])
        heavy["over_radiation"] = heavy["shift_GeV4"]/radiation
        plateau = mp.mpf(str(parent["inflation"]["V0_GeV4"]))
        heavy["over_plateau"] = heavy["shift_GeV4"]/plateau
        # Additional local metric coefficient INSIDE the first logarithm.
        # Keep the loop prescription and its matched couplings fixed.
        def physical(d):
            return Extended(m,[0,0],2*d*(u/m.M)**2).physical(y)
        per_unit = mp.diff(physical,0)*m.f**2/radiation
        placements = []
        for i in (0,1):
            offset = [dc,0] if i==0 else [0,dc]
            light = relax(m,y,vis,offset)
            both = relax(m,y,vis,[ds+offset[0],offset[1]])
            change = light["shift_GeV4"]
            linear = derivatives[i]*dc*m.f**2
            if abs(change/linear-1)>mp.mpf("1e-17"):
                raise ArithmeticError("light current left the leading regime")
            budget = change/radiation
            allowed = sorted((k-budget)/per_unit for k in (-1,1))
            placements.append(dict(log=i+1,light=light,both=both,slope=derivatives[i],
                                   first_order_GeV4=linear,over_radiation=budget,
                                   single_pair_ceiling_GeV=u/mp.sqrt(abs(budget)),
                                   second_pair_ceiling_GeV=u*mp.sqrt((1-abs(budget))/abs(budget)),
                                   increment_with_heavy_GeV4=both["shift_GeV4"]-heavy["shift_GeV4"],
                                   contact_interval=allowed))
        return dict(M_GeV=m.M,f_GeV2=m.f,planck_GeV=m.planck,wall=wall,bulk=bulk,
                    light_offset=dc,heavy_offset=ds,heavy=heavy,placements=placements,
                    d_response_over_radiation=per_unit)
