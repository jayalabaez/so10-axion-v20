"""High-precision local stationarity for the broken flavor sector.

Rigid F and D squares, plus a local quadratic expansion of the cold X loop.
Only the ten interacting complex fields are varied.
"""

from math import prod

import mpmath as mp

from v156_flavor import ETA, U


NAMES = ("S+","S-","D","C+","C-","Dc","J","X","A","B")
F = (2,-2,0,1,-1,0,-2,0,1,-1)


class Local:
    def __init__(self,data,v154,strength=1.):
        fit = data["top_stop_joint"]
        self.scale = M = mp.mpf(str(data["top_stop"]["M_GeV"]))
        self.f = mp.mpf(str(fit["f_GeV2"]))
        self.x = mp.mpf(str(fit["X_GeV"]))
        self.even,self.odd = [mp.mpf(str(v154["X_response"][k+"_GeV2"]))
                             for k in ("even","odd")]
        h = mp.mpf(".6")
        self.m = 2*mp.sqrt(self.f)
        self.g = mp.mpf(".3")
        self.delta = d = mp.mpf(str(ETA))*mp.mpf(str(strength))
        u = mp.mpf(str(U))
        self.initial = mp.matrix([M,M,0,u,u,0,0,self.x,0,0])
        # Each product lists field indices, with multiplicity. P is fixed at M.
        self.terms = [(1,(2,0,1)),(-M*M,(2,)),(1,(5,3,4)),(-u*u,(5,)),
                      (1,(6,3,3)),(-u*u/M,(6,0)),(self.f,(7,)),
                      (h/(2*M),(1,7,8,8)),(self.m,(8,9)),
                      (d*M,(3,9)),(d,(4,7,8)),(d*M,(4,8))]

    def matrices(self,z):
        size = len(z)
        w,j = mp.matrix(size,1),mp.matrix(size)
        third = []
        for c,ids in self.terms:
            for i,a in enumerate(ids):
                rem = ids[:i]+ids[i+1:]
                w[a] += c*prod(z[k] for k in rem)
                for l,b in enumerate(rem):
                    pair = rem[:l]+rem[l+1:]
                    j[a,b] += c*prod(z[k] for k in pair)
                    for p,d in enumerate(pair):
                        third.append((a,b,d,c*prod(z[k] for k in pair[:p]+pair[p+1:])))
        q = mp.matrix([f*v for f,v in zip(F,z)])
        D = mp.fdot(q,z)
        force = j*w+self.g**2*D*q
        force[7] += self.even*(z[7]-self.x)
        common = j*j+self.g**2*D*mp.diag(F)
        split = mp.matrix(size)
        for a,b,d,c in third:
            split[a,b] += c*w[d]
        real = common+split+2*self.g**2*q*q.T
        imag = common-split
        real[7,7] += self.even
        imag[7,7] += self.odd
        return force,real,imag,q,w,D

    def energy(self,z):
        value = sum(abs(sum(c*sum(prod(z[k] for k in ids[:i]+ids[i+1:])
                                   for i,j in enumerate(ids) if j==a)
                            for c,ids in self.terms))**2 for a in range(len(z)))
        value += self.g**2*sum(f*abs(t)**2 for f,t in zip(F,z))**2/2
        return value+self.even*(mp.re(z[7])-self.x)**2+self.odd*mp.im(z[7])**2

    def solve(self):
        z = self.initial.copy()
        for _ in range(20):
            grad,h,_,_,_,_ = self.matrices(z)
            if mp.norm(grad)/self.f**mp.mpf("1.5")<mp.mpf("1e-41"):
                break
            z -= mp.lu_solve(h,grad)
        grad,h,k,q,w,D = self.matrices(z)
        residual = mp.norm(grad)/self.f**mp.mpf("1.5")
        guard = mp.norm(k*q)/(self.f*mp.norm(q))
        even = list(mp.eigsy(h,eigvals_only=True))
        odd = list(mp.eigsy(k,eigvals_only=True))
        threshold = mp.mpf("1e-12")  # GeV², well below the lightest positive mode.
        eig = even+odd
        signs = [sum(t>threshold for t in eig),sum(abs(t)<=threshold for t in eig),
                 sum(t< -threshold for t in eig)]
        if residual>mp.mpf("1e-35") or guard>mp.mpf("1e-35"):
            raise ArithmeticError("flavor stationarity or gauge identity failed")
        return z,dict(inertia=signs,smallest_positive_GeV=mp.sqrt(min(t for t in eig if t>threshold)),
                      A_GeV=z[8],B_GeV=z[9],X_shift_GeV=z[7]-self.x,
                      B_source_GeV2=self.delta*self.scale*z[3],
                      shift_C_plus_GeV=z[3]-self.initial[3],
                      vacuum_change_GeV4=self.energy(z)-self.f**2,
                      D_GeV2=D,force_ok=True,gauge_null_ok=True)


def check(data,v154):
    with mp.workdps(85):
        rows = []
        for strength in (0.,1.,-1.,10.):
            _,case = Local(data,v154,strength).solve()
            if case["inertia"]!=[19,1,0]:
                raise ValueError("local flavor saddle")
            case["strength"] = strength
            rows.append(case)
        M = data["top_stop"]["M_GeV"]
        return dict(tests=rows,unsuppressed_source_GeV2=M*U,
                    unsuppressed_translation_GeV=M*U/(2*mp.sqrt(data["top_stop_joint"]["f_GeV2"])),
                    alignment_coefficient_GeV=U**2/M)
