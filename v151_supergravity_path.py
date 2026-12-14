"""Follow the escape direction in the V150 local action with fixed compensators."""

import mpmath as mp
import numpy as np

from v146_supergravity import X, N, TUNE, real
from v147_massive_flavors import transverse, hierarchy
from v148_fixed_vacuum import longitudinal, response
from v149_corrected_vacuum import evaluate
from v150_soft_flow import fit
from v150_joint_response import HIGGS, fit_spurion, spurion, visible
from v150_visible_vacuum import gauge_vevs
from v151_visible_path import neutral, relaxed, restoration_probe, trace_response, visible_slice


def signs(hidden,visible_values):
    # The visible polarization calculation runs in double precision, TeV².
    tol = 1.e-7
    return [int(sum(x>0 for x in hidden)+sum(visible_values>tol)),
            int(sum(x==0 for x in hidden)+sum(abs(visible_values)<=tol)),
            int(sum(x<0 for x in hidden)+sum(visible_values< -tol))]


class Path:
    def __init__(self,inputs):
        self.row = fit(inputs["fit"],loop=True)
        v = visible(self.row)
        self.m,self.y,_,_,_,_ = fit_spurion(self.row,v)
        self.eta = mp.mpf("1e12")/self.m.f**2
        self.offset = self.m.physical(self.y)+self.eta*v["value"]
        self.ref = self.raw(self.y)

    def raw(self,y):
        n = y[N[0]]
        return n/(self.m.bare+self.m.k*n*y[X])

    def fixed(self,r):
        """Fixed visible Higgs and wall fields, no readjustment of flux or couplings."""
        y = self.y.copy()
        y[X] = -r
        _,_,_,u,d = gauge_vevs(self.row)
        value = neutral(self.row,float(self.raw(y)/self.ref),u,d)[0]
        return self.m.physical(y)+self.eta*real(value)-self.offset

    def relax(self,r,saddle):
        """At fixed real X, solve the other tadpoles. For the saddle free X too."""
        m,row = self.m,self.row
        y = self.y.copy()
        y[X] = -real(r)
        keep = [i for i in range(TUNE) if saddle or i!=X]
        for _ in range(15):
            z = self.raw(y)/self.ref
            if not 0<z<12:
                raise ValueError("outside the continuation window")
            u,d = relaxed(row,float(z))
            grad,_ = trace_response(row,u,d,float(z))
            dz = real(grad[8])+2*z*real(row["x"][11]*u*u+row["x"][12]*d*d)-2*real(row["ew"]["b"]*u*d)
            s = evaluate(m,y)
            data = response(m,y,s)
            ell,_ = spurion(m,y)
            force = data["grad"]+self.eta*dz*z*ell
            rhs = mp.matrix([force[i] for i in keep])
            if max(map(abs,rhs))<real("1e-23"):
                return y,s,visible_slice(row,float(z))
            # Quasi-Newton preconditioner only. The final physical Hessian
            # below retains all messenger-spurion derivatives.
            jac = mp.matrix([[data["hessian"][i,j] for j in keep] for i in keep])
            for i,step in zip(keep,mp.lu_solve(jac,rhs),strict=True):
                y[i] -= step
        raise ValueError("constrained path lost stationarity")

    def curvature(self,y,s,v,saddle):
        m = self.m
        z = self.raw(y)/self.ref
        ell,ell2 = spurion(m,y)
        correction = mp.matrix(8)
        hidden = []
        for sign,slot in ((1,8),(-1,9)):
            cp = s if sign==1 else evaluate(m,y,-1)
            block = response(m,y,cp,sign)
            update = (sign*z*real(v["dz"])*(ell2+ell*ell.T)
                      +real(v["h"][slot,slot])*z**2*ell*ell.T)
            block["hessian"] += self.eta*update
            mat = longitudinal(m,y,block)/10**6
            deriv = 1000*z/(mp.sqrt(2)*m.planck)*m.frame(y).T*ell
            mix = deriv*mp.matrix([real(a) for a in v["h"][slot,:8]]).T
            # The inverse frame is triangular with no other entry on the
            # X row. Deleting its real X column enforces exactly d Re X=0.
            if not saddle and sign==1:
                keep = [i for i in range(TUNE) if i!=X]
                mat = mp.matrix([[mat[i,j] for j in keep] for i in keep])
                mix = mp.matrix([[mix[i,j] for j in range(8)] for i in keep])
            hidden.extend(mp.eigsy(mat,eigvals_only=True))
            correction += mix.T*mp.inverse(mat)*mix
            for i in range(2):
                for baryon in (False,True):
                    val = transverse(m,y,s,i,baryon,1,sign)+block["transverse_shift"]
                    hidden.extend([val/10**6]*(2 if baryon else (i+2)**2-1))
        schur = v["matrix"].copy()
        schur[np.ix_(HIGGS,HIGGS)] -= np.array(correction.tolist(),float)
        return signs(hidden,np.linalg.eigvalsh(schur)),min(hidden)

    def point(self,r,saddle=False):
        y,s,v = self.relax(r,saddle)
        inertia,lowest = self.curvature(y,s,v,saddle)
        expected = [158,3,1] if saddle else ([158,3,0] if v["vev_TeV"] else [161,0,0])
        if inertia!=expected or v["half_gradient"]>1.e-6:
            raise ValueError("unexpected path inertia or Higgs force")
        m = self.m
        rows = hierarchy(m,y,s)
        n = y[N[0]]
        eps = m.k*abs(n)/abs(m.bare+m.k*n*y[X])**2
        if eps>=real(".001") or min(t["quark_over_YM"] for t in rows)<10:
            raise ValueError("insufficient hierarchy")
        energy = m.physical(y)+self.eta*real(v["value"])-self.offset
        return dict(r=-y[X],relative_energy_in_f2=energy,
                    visible_vev_TeV=v["vev_TeV"],z=v["z"],
                    fractional_messenger_split=eps,free_real_X=saddle,
                    positive_zero_negative=inertia,hidden_min_m2_TeV2=lowest,
                    max_wall_shift=max(abs(y[i]-self.y[i]) for i in range(5,TUNE)))

    def trial(self,n):
        """Numerically evaluate an action along a path inside the heavy chart."""
        m = self.m
        # rho=1 is the core edge. X is harmonic in the annulus.
        outer = real("1.6")
        dist = 2300+self.y[X]
        a = dist/(1-outer**-2)
        nodes,weights = np.polynomial.legendre.leggauss(n)
        kin,vol = mp.mpf(0),self.fixed(mp.mpf(2300))/4
        for node,weight in zip(nodes,weights,strict=True):
            rho = 1+(1+real(node))*(outer-1)/2
            r = -self.y[X]+a*(rho**-2-outer**-2)
            y = self.y.copy()
            y[X] = -r
            log = m.logs(y)[0][m.site]
            metric = 1/log+m.a**2*r*r/log**2
            w = real(weight)*rho**3*(outer-1)/2
            kin += w*metric*(2*a/rho**3)**2
            vol += w*self.fixed(r)
        if vol>=0:
            raise ValueError("trial does not probe negative integrated energy")
        return dict(nodes=n,action=2*mp.pi**2*kin**2/(-4*vol),
                    radius_inverse_GeV=mp.sqrt(-kin/(2*vol*m.f)),
                    dimensionless_volume_integral=vol,dimensionless_kinetic_integral=kin)


def check_path(inputs):
    with mp.workdps(92):
        path = Path(inputs)
        saddle = path.point(173,True)
        points = [path.point(x) for x in (100,500,830,850,1300,2000,2200,2300)]
        if not (points[2]["relative_energy_in_f2"]>0>points[3]["relative_energy_in_f2"]):
            raise ValueError("equal energy bracket changed")
        z = restoration_probe(path.row)
        scale = (path.m.bare/path.m.k)*(1-1/z)-path.y[X]/z
        trials = [path.trial(n) for n in (48,96,192)]
        if abs(trials[-1]["action"]/trials[-2]["action"]-1)>real("1e-6"):
            raise ValueError("fixed-path scale test has not converged")
        return dict(saddle=saddle,constrained_points=points,restoration_z_probe=z,
                    restoration_r_at_fixed_N=scale,trial_profiles=trials,
                    false_r=-path.y[X],peak_X_abs_GeV=saddle["r"]*mp.sqrt(path.m.f),
                    fixed_at_2300=path.fixed(mp.mpf(2300)))
