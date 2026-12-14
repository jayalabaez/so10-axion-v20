"""Stationarity, cancellation and full CP-even and CP-odd mass blocks."""

import mpmath as mp

from v146_supergravity import (CHARGES,D2,D3,N,P,POWERS,SIZE,TUNE,X,derivatives)


def evaluate(model,y,sign=1):
    """U=exp(−k)V/f². At U=0 and dU=0 its Hessian needs only exp(k)."""
    if sign not in (1,-1):
        raise ValueError("use +1 for real, −1 for imaginary variations")
    k,dk,g,a = model.geometry(y)
    w,d,h,third = derivatives(model.terms,y)
    indices = range(SIZE)
    f = [d[i]+dk[i]*w for i in indices]
    af = [a[i]*f[i] for i in indices]
    u = sum(af[i]*f[i] for i in indices)-3*w*w+model.loop(y[X],y[N[0]])-model.cw0
    # b_i = derivative of k_i along the real axis, or along imaginary / i.
    b = [sign*z for z in g]
    c,da,dda = ([mp.mpf(0)]*SIZE for _ in range(3))
    for i,base in enumerate(model.zref):
        r = base+y[i]
        b[i] = 2*g[i] if sign==1 else 0
        if sign==1:
            c[i],da[i],dda[i] = -1/r**3,8*r,8
    du = mp.matrix(SIZE,1)
    jac = h.copy()
    for i in indices:
        for j in indices:
            jac[i,j] += dk[i]*d[j]
        jac[i,i] += b[i]*w
    if sign==1:
        for j in indices:
            du[j] = (2*sum(af[i]*jac[i,j] for i in indices)
                     +da[j]*f[j]**2-6*w*d[j])
    curv = 2*jac.T*mp.diag(a)*jac
    for i,j,l,value in third:
        curv[j,l] += 2*sign*af[i]*value
    contraction = sum(af[i]*dk[i] for i in indices)
    for j in indices:
        for l in range(j+1):
            curv[j,l] += (2*sign*((contraction-3*w)*h[j,l]+af[j]*b[j]*d[l]+af[l]*b[l]*d[j])
                          -6*d[j]*d[l]+2*da[j]*f[j]*jac[j,l]+2*da[l]*f[l]*jac[l,j])
            if j==l:
                curv[j,j] += 2*af[j]*c[j]*w+dda[j]*f[j]**2
            else:
                curv[l,j] = curv[j,l]
    # The small loop part is differentiated separately at high precision.
    x,n = y[X],y[N[0]]
    unit = 1 if sign==1 else mp.j
    loop = lambda dx,dn:model.loop(x+unit*dx,n+unit*dn)
    for index,axis in ((X,lambda t:loop(t,0)),(N[0],lambda t:loop(0,t))):
        if sign==1:
            du[index] += mp.diff(axis,0)
        curv[index,index] += mp.diff(axis,0,2)
    curv[X,N[0]] += mp.diff(loop,(0,0),(1,1))
    curv[N[0],X] = curv[X,N[0]]
    return dict(k=k,dk=dk,g=g,a=a,w=w,f=f,af=af,u=u,du=du,curv=curv)


def seed(model):
    """Relax the heavy F terms at fixed X and W0 before the energy solve."""
    y = model.start()
    rows = [i for i in range(TUNE) if i!=X]
    for _ in range(5):
        w,d,h,_ = derivatives(model.terms,y)
        _,dk,g,_ = model.geometry(y)
        rhs = mp.matrix([d[i]+dk[i]*w for i in rows])
        jac = mp.matrix([[h[i,j]+dk[i]*d[j]+(g[i]*w*(2 if i<2 else 1) if i==j else 0)
                          for j in rows] for i in rows])
        for i,delta in zip(rows,mp.lu_solve(jac,rhs),strict=True):
            y[i] -= delta
    return y


def solve(model,initial=None,digits=62):
    """Newton solve dU/dy=0 for all fields plus U=0 for the tadpole."""
    y = seed(model) if initial is None else list(initial)
    for iteration in range(20):
        state = evaluate(model,y)
        lhs = state["curv"].copy()
        rhs = state["du"].copy()
        for j in range(SIZE):
            lhs[TUNE,j] = state["du"][j]
        rhs[TUNE] = state["u"]
        residual = max(map(abs,rhs))
        if residual < mp.power(10,-digits):
            return y,state,iteration,residual
        step = mp.lu_solve(lhs,rhs)
        y = [x-step[j] for j,x in enumerate(y)]
    raise ValueError("failed to solve the simultaneous supergravity equations")


def transverse_block(model,y,state,i,baryon,sign):
    """One normalized traceless mode or one baryon combination plus its driver.

    Use unit trace-norm generators and a local meson chart rho I+T+eta I.
    Baryons are diagonalized with (B±Btilde)/sqrt(2); the minus channel
    exchanges CP spectra by a phase rotation of both fields.
    """
    n = i+2
    driver = D2+i
    rho = model.rho(y,i)
    power = 1-n if baryon else -1
    coeff = model.c[i]/mp.sqrt(n)*rho**power
    mass = coeff*y[driver]
    mixing = model.c[i]
    if baryon and i==1:
        mixing *= model.v[1]/model.mediator
    # W adds mass*T²/2 + mixing*T*driver. Contract the third derivative
    # with the (possibly nonzero) F terms of all the background fields.
    am = mp.matrix([[mass,mixing],[mixing,0]])
    af,dk,w = state["af"],state["dk"],state["w"]
    directional = af[driver]*coeff
    for j,q in enumerate(CHARGES[i]):
        directional += af[j]*mass*power*q/n
    for j,p in POWERS[i].items():
        directional += af[j]*mass*power*p/(n*y[j])
    g = [(model.v[i]/model.planck)**2,mp.mpf(1)]
    mat = am+sign*w*mp.diag(g)
    block = 2*mat.T*mp.diag([1/t for t in g])*mat
    block += 2*sign*(mp.fdot(af,dk)-3*w)*am
    block[0,0] += 2*sign*directional
    return block,g


def mass_matrix(model,state,block,g):
    # The kinetic term has no factor 1/2 for a complex field.
    norm = mp.diag([1/mp.sqrt(t) for t in g])
    return mp.exp(state["k"])*(model.f/model.planck)**2/2*norm*block*norm


def spectrum(model,y,state):
    blocks = {}
    for sign,label in ((1,"real"),(-1,"imag")):
        deriv = state if sign==1 else evaluate(model,y,sign)
        mat = mass_matrix(model,state,deriv["curv"][:TUNE,:TUNE],state["g"][:TUNE])
        blocks["longitudinal_"+label] = (1,list(mp.eigsy(mat,eigvals_only=True)))
        for i in range(2):
            for baryon in (False,True):
                key = ("baryon" if baryon else "traceless")+str(i+2)+"_"+label
                block,metric = transverse_block(model,y,state,i,baryon,sign)
                matrix = mass_matrix(model,state,block,metric)
                blocks[key] = (2 if baryon else (i+2)**2-1,list(mp.eigsy(matrix,eigvals_only=True)))
    if sum(n*len(e) for n,e in blocks.values()) != 94:
        raise ValueError("unexpected number of real modes")
    return blocks
