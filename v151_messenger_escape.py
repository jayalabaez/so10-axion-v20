"""V151. Canonical rigid messenger model matched on the heavy branch."""

import mpmath as mp

from v145_wall_breaking import cw
from v146_supergravity import real
from v149_hexagonal_sum import winding


class Escape:
    """Use inside an mp.workdps context. Fields are in units of sqrt(f)."""

    def __init__(self,parent,strength=1,cutoff=".01"):
        point = parent["top_stop_joint"]
        self.f = real(point["f_GeV2"])
        self.M = real(parent["top_stop"]["M_GeV"])
        self.b = real(point["bare_mass_GeV"])/mp.sqrt(self.f)
        self.h,self.m,self.k = map(real,(".6","2",".2"))
        self.n = point["active_chiral_components"]
        self.strength = real(strength)
        self.alpha = self.strength*real(point["active_winding_index"])*self.k**2/(16*mp.pi**2*48)
        self.length = 4*mp.pi*mp.sqrt(self.f)/(mp.sqrt(3)*30*self.M)
        self.cutoff = real(cutoff)
        if not 0<self.cutoff<=real(".05") or self.strength<0:
            raise ValueError("invalid matching or winding strength")
        self.guard = mp.sqrt(self.k/self.cutoff)
        self.zero = self.b/self.k
        self.valid = (self.b-self.guard)/self.k
        self.wall_cost = self.f/self.M**2
        if not 2300<self.valid or 3*self.b*self.length>=real(".001"):
            raise ValueError("outside the chosen mass interval")
        self.false = mp.findroot(lambda r:mp.diff(self.origin,r),(.03,.15))
        self.vf = self.origin(self.false)
        if not 0<self.false<1 or self.vf<=0:
            raise ValueError("false stationary point lost")

    def or_energy(self,r):
        # No messenger determinant in this call.
        return cw(r,0,4,0,self.h,self.m,0)

    def gauge_energy(self,p):
        """Split messenger CW and the V149 finite winding term on the heavy side."""
        if p<=mp.sqrt(self.k):
            raise ValueError("do not evaluate the heavy loop through the tachyon")
        def kernel(s):
            return s*s*(mp.log(s/self.m**2)-mp.mpf("1.5"))
        t = p*p
        split = kernel(t+self.k)+kernel(t-self.k)-2*kernel(t)
        return self.n*split/(64*mp.pi**2)-self.alpha*winding(p*self.length)

    def effective_mass(self,p):
        # C1 continuation of the logarithms only. The tree mass is untouched.
        if p<self.guard:
            return (self.guard+p*p/self.guard)/2
        if p>2*self.b:
            return self.b*(3-mp.exp(2-p/self.b))
        return p

    def weight(self,r,p):
        return 1+self.or_energy(r)+self.gauge_energy(self.effective_mass(p))

    def origin(self,r):
        """Potential at zero messenger fields and X=-r sqrt(f), r nonnegative."""
        return self.weight(r,abs(self.b-self.k*r))

    def valley(self,r,q,frozen=False):
        """Canonical real D-flat pair, relative to the false vacuum."""
        p = abs(self.b-self.k*r)
        t = self.k*q*q/4
        cost = self.wall_cost*r*r*t*t if frozen else 0
        return self.weight(r,p)*(1-t)**2+p*p*q*q/2+cost-self.vf

    def minimize_pair(self,r,frozen=False):
        p = abs(self.b-self.k*r)
        z = self.weight(r,p)
        cost = self.wall_cost*r*r if frozen else 0
        t = max(mp.mpf(0),(z-p*p/self.k)/(z+cost))
        return 2*mp.sqrt(t/self.k)

    def general(self,x,a,b,fields,frozen=False):
        """Full rigid F potential, dropping the positive gauge D squares.

        A unitary Takagi basis turns every conjugate pair into two diagonal
        coordinates. x is signed here, unlike r on the negative real ray.
        """
        if len(fields)!=self.n:
            raise ValueError("wrong number of active messenger components")
        p = abs(self.b+self.k*x)
        t = self.k*sum(v*v for v in fields)/2
        fx = 1+self.h*a*a/2+t
        return (self.weight(abs(x),p)*abs(fx)**2+abs(self.h*x*a+self.m*b)**2
                +self.m**2*abs(a)**2+p*p*sum(abs(v)**2 for v in fields)
                +(self.wall_cost*abs(x*t)**2 if frozen else 0)-self.vf)

    def landmarks(self):
        peak = mp.findroot(lambda r:mp.diff(self.origin,r),(40,550),solver="anderson")
        crossing = mp.findroot(lambda r:self.origin(r)-self.vf,(peak,2300),solver="anderson")
        tree = self.zero-1/mp.sqrt(self.k)
        critical = mp.findroot(lambda r:(self.b-self.k*r)**2-self.k*self.origin(r),
                               (self.valid,self.zero),solver="anderson")
        q = 2/mp.sqrt(self.k)
        if not (self.false<peak<crossing<2300<self.valid<critical<self.zero
                and self.valley(self.zero,q,True)<0):
            raise ValueError("branch order or endpoint energy changed")
        return dict(false_r=self.false,peak_r=peak,first_sampled_return_r=crossing,
                    peak_height_in_f2=self.origin(peak)-self.vf,
                    peak_split=self.k/(self.b-self.k*peak)**2,
                    crossing_split=self.k/(self.b-self.k*crossing)**2,
                    guard_r=self.valid,tree_tachyon_r=tree,continued_tachyon_r=critical,
                    mass_zero_r=self.zero,mass_zero_X_GeV=-self.zero*mp.sqrt(self.f),
                    q_at_cancellation=q,endpoint_relaxed_in_f2=self.valley(self.zero,q),
                    endpoint_fixed_wall_in_f2=self.valley(self.zero,q,True),
                    frozen_wall_cost_in_f2=self.wall_cost*self.zero**2,
                    false_curvature_in_f=mp.diff(self.origin,self.false,2)/2,
                    transverse_X_curvature_in_f=mp.diff(
                        lambda v:self.weight(abs(-self.false+mp.j*v),
                                             abs(self.b+self.k*(-self.false+mp.j*v))),0,2)/2)
