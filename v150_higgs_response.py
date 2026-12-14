"""Higgs and common messenger spurion derivatives through the top/stop loop."""

from math import log, pi, sqrt

import numpy as np

from v150_soft_flow import PIVOT
from v150_visible_vacuum import background, gauge_vevs


def matrices(row,p):
    """p contains 8 canonical real Higgs shifts then Re(z)-1 and Im(z).

    z multiplies the holomorphic soft terms, |z|² multiplies the scalar
    soft masses. The 3-by-3 matrix acts on Q3_up,Q3_down,conjugate(U3).
    Include the left bottom component even with bottom Yukawa set to zero
    in the loop. This is required for arbitrary Higgs orientations.
    """
    x,ew = row["x"],row["ew"]
    yt,mu = x[3],ew["mu"]
    hp,h,d,dm = background(row)[:4]+(p[:4]+1j*p[4:8])/sqrt(2)
    z = 1+p[8]+1j*p[9]
    v = np.array([h,-hp])
    mt2 = yt**2*(abs(h)**2+abs(hp)**2)
    mat = np.diag([x[6],x[6],x[7]]).astype(complex)*abs(z)**2
    mat[:2,:2] += yt**2*np.outer(v.conj(),v)
    mat[2,2] += mt2
    mat[2,:2] = yt*(x[18]*z*v-mu*np.conjugate([d,dm]))
    mat[:2,2] = mat[2,:2].conj()
    return mat,np.array([[mt2]])


def spectral_loop(row):
    """Tr K(M²) derivatives by divided differences, no eigenvector derivatives."""
    q2 = (PIVOT/1000)**2
    basis = np.eye(10)
    value = 0.
    gradient = np.zeros(10)
    hess = np.zeros((10,10))
    center = matrices(row,np.zeros(10))
    plus = [matrices(row,t) for t in basis]
    minus = [matrices(row,-t) for t in basis]
    pairs = {(i,j):matrices(row,basis[i]+basis[j]) for i in range(10) for j in range(i)}
    for idx,multiplicity in enumerate((1,-2)):
        m = center[idx]
        lam,vec = np.linalg.eigh(m)
        if min(lam)<=0:
            raise ValueError("outside the positive top/stop chart")
        pref = multiplicity*3/(32*pi**2)
        fp = 2*lam*(np.log(lam/q2)-1)
        value += pref*np.sum(lam**2*(np.log(lam/q2)-1.5))
        divided = np.empty((len(lam),len(lam)))
        for a,b in np.ndindex(divided.shape):
            divided[a,b] = (2*log(lam[a]/q2) if a==b else
                            (fp[a]-fp[b])/(lam[a]-lam[b]))
        def rotate(mat):
            return vec.conj().T@mat@vec
        first = [rotate((plus[i][idx]-minus[i][idx])/2) for i in range(10)]
        for i in range(10):
            gradient[i] += pref*np.dot(fp,np.diag(first[i]).real)
            for j in range(i+1):
                if i==j:
                    second = plus[i][idx]+minus[i][idx]-2*m
                else:
                    second = pairs[i,j][idx]-plus[i][idx]-plus[j][idx]+m
                curv = np.dot(fp,np.diag(rotate(second)).real)
                curv += np.sum(divided*first[i]*first[j].T).real
                hess[i,j] += pref*curv
                hess[j,i] = hess[i,j]
    return value,gradient,hess


def responses(row):
    """Only the additional derivatives needed beyond the visible tree matrix."""
    x,b = row["x"],row["ew"]["b"]
    _,_,_,u,d = gauge_vevs(row)
    a = x[11]*u*u+x[12]*d*d
    value,grad,h = spectral_loop(row) if row["loop"] else (0.,np.zeros(10),np.zeros((10,10)))
    grad[8] += 2*(a-b*u*d)
    h[8,8] += 2*a
    h[9,9] += 2*a
    h[8,1:3] += sqrt(2)*np.array([2*x[11]*u-b*d,2*x[12]*d-b*u])
    h[9,5:7] += sqrt(2)*b*np.array([d,u])
    h[:8,8:] = h[8:,:8].T
    return value,grad,h
