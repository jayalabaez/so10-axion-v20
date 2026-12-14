"""Frozen V150 coefficients with a parity-breaking wall in the first logarithm.

The 17 V150 complex coordinates retain their own normalization. C,T,D,E,A,B
are dimensionful. The visible contribution retains its first derivative in
log |z| at the old visible expectation values, as in V157.
"""

import mpmath as mp

import susy_v150_visible_and_hidden_stability_audit as ref
import v150_joint_response as coupled
from v146_supergravity import X,N,TUNE,derivatives
from v149_hexagonal_sum import winding
from v158_jet import Jet
from v158_threshold import correction


C,T,D,E,A,B = range(TUNE,TUNE+6)
DIM = TUNE+6
LABELS = ("C","T","D","E","A","B")


def old_w(m,y,axis):
    """Holomorphic W and its first derivatives, expanded along one CP block."""
    w,g,h,third = derivatives(m.terms,list(y[:TUNE])+[m.fixed])
    second = [{} for _ in range(TUNE)]
    for i,j,k,c in third:
        if max(i,j,k)<TUNE and j<=k:
            second[i][j,k] = c*axis**2
    cols = range(TUNE)
    value = Jet(w,{i:axis*g[i] for i in cols if g[i]},
                {(i,j):axis**2*h[i,j] for i in cols for j in range(i,TUNE) if h[i,j]})
    d = [Jet(g[i],{j:h[i,j]*axis for j in cols if h[i,j]},second[i]) for i in cols]
    return value,d


def loop(m,y,axis):
    a,b = X,N[0]
    def fn(x,n):
        return m.loop(y[a]+axis*x,y[b]+axis*n)-m.cw0
    g = {a:mp.diff(fn,(0,0),(1,0)),b:mp.diff(fn,(0,0),(0,1))}
    h = {(a,a):mp.diff(fn,(0,0),(2,0)),(b,b):mp.diff(fn,(0,0),(0,2)),
         (a,b):mp.diff(fn,(0,0),(1,1))}
    return Jet(fn(0,0),g,h)


class Model:
    def __init__(self):
        row = ref.soft.fit(ref.inputs()["refitted_inputs"]["fit"],loop=True)
        self.vis = coupled.visible(row)
        m,y,self.reference,self.wall,self.bulk,_ = coupled.fit_spurion(row,self.vis)
        self.m = m
        self.y = list(y[:TUNE])
        self.eta = mp.mpf("3e-13")
        self.u = mp.mpf(10000)
        self.lam = mp.mpf(".30")
        self.kappa = mp.mpf(".40")
        self.Q = None
        self.heavy_ratio = mp.mpf(0)
        self.tree_ratio = mp.mpf(".5")
        self.t = self.eta*m.M
        self.ref_z = y[N[0]]/(m.bare+m.k*y[N[0]]*y[X])
        if any(m.slopes) or m.site!=0 or abs(m.physical(y)*m.f**2+10**12*self.vis["value"])>1.e-9:
            raise ValueError("expected calibrated V150 first-log branch")

    def seed(self,branch):
        if branch=="mixed":
            c,t = mp.sqrt(self.u**2-self.t**2),-self.t
        elif branch in ("plus","minus"):
            c,t = mp.mpf(0),self.u*(1 if branch=="plus" else -1)
        else:
            raise ValueError("unknown branch")
        return self.y+[c,t]+[mp.mpf(0)]*4

    def heavy_current(self,s):
        """Change in the X current, its first s derivative and its metric.

        s=|X|². Match the field-independent wave function at X=0.
        """
        b = (self.tree_ratio/self.m.M)**2
        q = b*s
        c = (self.tree_ratio*self.heavy_ratio)**2/(16*mp.pi**2)
        log = (1+q).log() if isinstance(q,Jet) else mp.log1p(q)
        return -c*((1+q)*log-q)/b,-c*log,-c*(log+q/(1+q))

    def energy(self,y,contact,axis=1,probe=False):
        """V/f² and exact first and second derivatives on the real background.

        In probe mode add independent test variations of old W, dW and r.
        They give the spectator curvatures without freezing the new F terms.
        """
        m = self.m
        F,f = m.planck,m.f
        fields = [Jet(v,{i:axis}) for i,v in enumerate(y)]
        c,t,d,e,a,b = fields[TUNE:]
        x = fields[X]*mp.sqrt(f)
        n = fields[N[0]]
        w,grad = old_w(m,y,axis)
        r = 1+2*fields[0].real()/m.lengths[0]+6*m.wall**2
        other = 1+2*fields[1].real()/m.lengths[1]
        r -= sum(m.weights[i]*fields[i].square() for i in range(2,TUNE))
        if probe:
            w += Jet(0,{DIM:1})
            for i in range(TUNE):
                grad[i] += Jet(0,{DIM+1+i:1})
            r += Jet(0,{DIM+1+TUNE:1})
        # J = sum |L_i|² (1+d_i |X|²/M²). Use the full inverse matter
        # metric, including X-L off-diagonal entries, by a Schur complement.
        chi = [mp.mpf(v)/m.M**2 for v in contact]+[0,0]
        if len(chi)!=6:
            raise ValueError("need C,T,D,E contacts")
        L = fields[TUNE:]
        z = [1+k*x.square() for k in chi]
        current,slope,curvature = self.heavy_current(x.square())
        r -= (current+sum(q*p.square() for q,p in zip(z,L)))/F**2
        schur = 1+curvature+sum(k*p.square()/q for k,p,q in zip(chi,L,z))
        if min(r.v,other.v,schur.v,*(q.v for q in z))<=0:
            raise ValueError("nonpositive matter or logarithm metric")
        alpha,beta = (m.lengths[i]*grad[i] for i in range(2))
        mass = m.m*mp.sqrt(f)
        wc = self.lam*(c*c+t*t-self.u**2)
        we = self.kappa*c*(t+self.t)
        w += (d*wc+e*we+mass*a*b+m.h*x*a*a/2)/(f*F)
        dL = [2*self.lam*d*c+self.kappa*e*(t+self.t),2*self.lam*d*t+self.kappa*e*c,
              wc,we,mass*b+m.h*x*a,mass*a]
        dl = [g/f+q*p.conj()*alpha/F for p,g,q in zip(L,dL,z)]
        dx = grad[X]/m.a+m.h*a*a/(2*f)
        dx += (1+slope+sum(k*p.square() for k,p in zip(chi,L)))*x.conj()*alpha/F
        dx -= x.conj()*sum(k*p*g/q for k,p,g,q in zip(chi,L,dl,z))
        matter = dx.square()/schur+sum(g.square()/q for g,q in zip(dl,z))
        for i in range(2,TUNE):
            if i!=X:
                g = m.weights[i]
                matter += (grad[i]+g*fields[i].conj()*alpha).square()/g
        matter += loop(m,y,axis)
        U = (r*alpha-w).square()+(other*beta-w).square()-3*w.square()+r*matter
        # Same nonlocal V149 diagram, with the current-dependent r.
        messenger = m.bare+m.k*n*fields[X]
        action = 48+fields[0].real()-2*fields[1].real()+m.kinetic
        pref = m.prefactor*r*r*r*n.square()/(other*action)
        length = m.length*mp.sqrt(f)*r*messenger.square().sqrt()
        kernel = length.log().compose(*(winding(length.v,j) for j in range(3)))
        volume = 1/(r*other)
        total = volume*(U+pref*kernel+self.wall)+volume.sqrt()*self.bulk
        if self.Q:
            total += correction(self,fields,contact,self.Q)/f**2
        logz = ((n/messenger).square()/self.ref_z**2).log()/2
        return total+10**12/f**2*(self.vis["value"]+self.vis["dz"]*logz)

    def stationary(self,contact,branch="mixed"):
        y = self.seed(branch)
        for _ in range(14):
            energy = self.energy(y,contact)
            g,h = energy.blocks(DIM)
            if max(map(abs,g))<mp.mpf("1e-60"):
                return y,energy
            step = mp.lu_solve(h,g)
            y = [v-d for v,d in zip(y,step)]
        raise ArithmeticError("wall solve failed")

    def metric(self,y,contact):
        m,F = self.m,self.m.planck
        chi = [mp.mpf(v)/m.M**2 for v in contact]+[0,0]
        x = y[X]*mp.sqrt(m.f)
        z = [1+k*x*x for k in chi]
        g = mp.diag(m.weights[:TUNE]+[v/F**2 for v in z])
        v = g*mp.matrix(y)
        r = 1+2*y[0]/m.lengths[0]+6*m.wall**2-mp.fdot(v,y)
        current,slope,curvature = self.heavy_current(x*x)
        r -= current/F**2
        second = 1+2*y[1]/m.lengths[1]
        for j,k in enumerate(chi,TUNE):
            g[X,X] += m.a**2*k*y[j]**2
            g[X,j] = g[j,X] = k*x*y[j]*mp.sqrt(m.f)/F**2
        v[X] = (g[X,X]+m.a**2*slope)*y[X]
        g[X,X] += m.a**2*curvature
        v[0] = -1/m.lengths[0]
        out = g/r+v*v.T/r**2
        out[1,1] += 1/(second*m.lengths[1])**2
        return out
