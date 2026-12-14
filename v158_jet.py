"""Sparse second derivatives of real paths through complex fields."""

import mpmath as mp


def add(x,y):
    out = x.copy()
    for k,v in y.items():
        out[k] = out.get(k,0)+v
    return out


def scale(x,c):
    return {k:c*v for k,v in x.items()} if c else {}


def cross(g,h):
    """Upper triangle of g h^T + h g^T."""
    out = {}
    for i,a in g.items():
        for j,b in h.items():
            k = (i,j) if i<=j else (j,i)
            out[k] = out.get(k,0)+a*b*(2 if i==j else 1)
    return out


class Jet:
    def __init__(self,v,g=None,h=None):
        self.v,self.g,self.h = v,g or {},h or {}

    def __add__(self,x):
        if isinstance(x,Jet):
            return Jet(self.v+x.v,add(self.g,x.g),add(self.h,x.h))
        return Jet(self.v+x,self.g,self.h)

    __radd__ = __add__

    def __neg__(self):
        return self*(-1)

    def __sub__(self,x):
        return self+(-x)

    def __rsub__(self,x):
        return (-self)+x

    def __mul__(self,x):
        if not isinstance(x,Jet):
            return Jet(self.v*x,scale(self.g,x),scale(self.h,x))
        h = add(scale(self.h,x.v),scale(x.h,self.v))
        return Jet(self.v*x.v,add(scale(self.g,x.v),scale(x.g,self.v)),add(h,cross(self.g,x.g)))

    __rmul__ = __mul__

    def compose(self,value,first,second):
        return Jet(value,scale(self.g,first),
                   add(scale(self.h,first),scale(cross(self.g,self.g),second/2)))

    def reciprocal(self):
        r = mp.mpf(1)/self.v
        return self.compose(r,-r*r,2*r**3)

    def __truediv__(self,x):
        return self*(x.reciprocal() if isinstance(x,Jet) else mp.mpf(1)/x)

    def __rtruediv__(self,x):
        return self.reciprocal()*x

    def log(self):
        return self.compose(mp.log(self.v),1/self.v,-1/(self.v*self.v))

    def sqrt(self):
        r = mp.sqrt(self.v)
        return self.compose(r,1/(2*r),-1/(4*r**3))

    def conj(self):
        return Jet(mp.conj(self.v),{k:mp.conj(x) for k,x in self.g.items()},
                   {k:mp.conj(x) for k,x in self.h.items()})

    def real(self):
        return (self+self.conj())/2

    def square(self):
        return self*self.conj()

    def blocks(self,n):
        a,b = mp.matrix(n,1),mp.matrix(n)
        for k,v in self.g.items():
            a[k] = mp.re(v)
        for (i,j),v in self.h.items():
            b[i,j] = b[j,i] = mp.re(v)
        return a,b
