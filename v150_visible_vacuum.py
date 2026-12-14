"""Global inequalities and the complete 98-real-coordinate visible tree potential."""

from fractions import Fraction
from math import sqrt

import numpy as np
from scipy.optimize import brentq

from v150_soft_flow import VEV


def gauge_vevs(row):
    x,t = row["x"],row["ew"]["tan_beta"]
    gy,g2,g3 = 8*np.pi**2/x[:3]*[.6,1,1]
    d = VEV/sqrt(1+t*t)
    return gy,g2,g3,t*d,d


def flat_ray(row):
    """Hu, a spectator sneutrino, charged L3 and E3 on a D- and F-flat ray."""
    x,ew = row["x"],row["ew"]
    index = x[11]+x[16]
    linear = abs(ew["mu"])*(x[16]+x[9]+x[10])/x[5]
    result = dict(coefficient_TeV2=index,linear_TeV3=linear,
                  fixed_scale_unbounded=bool(index<0))
    if index<0:
        def coeff(scale):
            state = row["run"](np.log(scale/row["messenger"]))
            return state[11]+state[16]
        result["fixed_zero_field_TeV"] = -linear/index
        if coeff(row["messenger"])>0:
            result["coefficient_crossing_scale_TeV"] = brentq(coeff,1.e4,row["messenger"])/1000
        result["coefficient_at_fixed_zero_field_TeV2"] = coeff(-1000*linear/index)
    return result


def margins(row,share=-5.,young=2.):
    """Sufficient global certificate, in TeV. No restriction to neutral fields."""
    if row["loop"]:
        raise ValueError("the tree inequality cannot certify a loop potential")
    x,ew = row["x"],row["ew"]
    gy,g2,_,vu,vd = gauge_vevs(row)
    at,ab,al = x[18:21]
    # Complete squares with F_Q, F_U, F_D and F_L. L,E refer to tau.
    m = np.minimum(x[6:11],x[13:18])-np.array(
        [share**2,(at-share)**2,(ab-share)**2,al**2,0])
    q,u,d,l,e = m
    a = ew["b"]/young-x[11]
    hd = x[12]-ew["b"]*young
    c = min(q,l,hd)
    if not (min(m)>0 and c>a>0):
        raise ValueError("wide-field inequality failed")
    # A putative competitor must satisfy both inequalities simultaneously.
    h2 = 2*c*c/(g2*(c-a))
    k2 = a*h2/hd
    # Bound |T3-Q sin² theta| by one for every sfermion.
    shift = (gy+g2)*(vu**2-vd**2)/2
    q,u,d,l,e = m-shift
    yt,yb,yl = x[3:6]
    if min(q,u,d,l,e)<=0:
        raise ValueError("negative shifted mass")
    cq = ew["mu"]**2*((yt**2*k2/u)+(yb**2*h2/d))/q
    cl = ew["mu"]**2*yl**2*h2/(l*e)
    if not (min(ew["b"],vu-vd)>0 and max(cq,cl)<1):
        raise ValueError("bounded-field inequality failed")
    return dict(share_TeV=share,young=young,reserves_TeV2=m.tolist(),
                A_TeV2=a,D_TeV2=hd,C_TeV2=c,h_limit_TeV=sqrt(h2),d_limit_TeV=sqrt(k2),
                d_shift_bound_TeV2=shift,quark_schur_ratio=cq,lepton_schur_ratio=cl,
                minimum_TeV4=-(gy+g2)*(vu**2-vd**2)**2/8)


def rational_envelope(row):
    """Sufficient conditions with deliberately rounded rational margins.

    These are inequalities on inputs of the tree potential. They do not
    enclose truncation errors of the RG or the loop approximation.
    """
    proof = margins(row)
    q2 = gauge_vevs(row)[1]
    if (min(np.array(proof["reserves_TeV2"])-[136,77,89,40,12])<0
            or proof["D_TeV2"]<38 or proof["A_TeV2"]>22 or q2<.39
            or proof["d_shift_bound_TeV2"]>1 or abs(row["ew"]["mu"])>4.4
            or np.any(abs(row["x"][3:6])>[.82,.17,.12])):
        raise ValueError("outside the declared sufficient box")
    h2 = 2*38**2/(Fraction(39,100)*(38-22))
    d2 = Fraction(22,38)*464
    mq = Fraction(44,10)**2*(Fraction(82,100)**2*270/76+Fraction(17,100)**2*464/88)/135
    ml = Fraction(44,10)**2*Fraction(12,100)**2*464/(39*11)
    if h2>=464 or d2>=270 or max(mq,ml)>=1:
        raise ValueError("inequality failed")
    return dict(h2_bound=str(h2),d2_bound=str(d2),quark_max=str(mq),lepton_max=str(ml))


def background(row):
    _,_,_,vu,vd = gauge_vevs(row)
    v = np.zeros(49,complex)
    v[1],v[2] = vu,vd
    return v


def electroweakinos(row):
    """Tree Takagi and singular values for the reduced uncolored fermions."""
    gy,g2,_,u,d = gauge_vevs(row)
    bino,wino,_ = row["ew"]["gaugino"]
    mu = row["ew"]["mu"]
    s,c = sqrt(gy/2),sqrt(g2/2)
    neutral = np.array([[bino,0,-s*d,s*u],[0,wino,c*d,-c*u],
                        [-s*d,c*d,0,-mu],[s*u,-c*u,-mu,0]])
    charged = np.array([[wino,sqrt(g2)*u],[sqrt(g2)*d,mu]])
    return dict(neutralino_TeV=np.sort(abs(np.linalg.eigvalsh(neutral))),
                chargino_TeV=np.sort(np.linalg.svd(charged,compute_uv=False)))


def potential(row,fields):
    """Vectorized tree potential in TeV^4. Input shape (samples,49).

    Hu=(+,0), Hd=(0,-). For each family use Q=(up colors,down colors),
    U^c,D^c,L=(sneutrino,charged),E^c. All conjugate singlets are chiral.
    """
    x,ew = row["x"],row["ew"]
    yt,yb,yl = x[3:6]
    gy,g2,g3,_,_ = gauge_vevs(row)
    mu,b = ew["mu"],ew["b"]
    at,ab,al = x[18:21]
    def norm(a):
        return (abs(a)**2).reshape(len(a),-1).sum(axis=1)
    def dot(a,b):
        return (a*b).sum(axis=1)
    hp,h,d,dm = fields[:,:4].T
    hu,hd = fields[:,:2],fields[:,2:4]
    v = x[11]*norm(hu)+x[12]*norm(hd)+2*b*(hp*dm-h*d).real
    hyper = norm(hu)-norm(hd)
    z = norm(hp)+norm(d)-norm(h)-norm(dm)
    off = hp.conj()*h+d.conj()*dm
    color = np.zeros((len(fields),3,3),complex)
    for i in range(3):
        col = fields[:,4+15*i:19+15*i]
        up,dn,u,r = (col[:,j:j+3] for j in (0,3,6,9))
        nu,l,e = col[:,12:15].T
        v += np.array([norm(up)+norm(dn),norm(u),norm(r),norm(nu)+norm(l),norm(e)]).T@(
            x[6:11] if i==2 else x[13:18])
        hyper += ((norm(up)+norm(dn)-4*norm(u)+2*norm(r))/3
                  -norm(nu)-norm(l)+2*norm(e))
        z += norm(up)-norm(dn)+norm(nu)-norm(l)
        off += dot(up.conj(),dn)+nu.conj()*l
        for a in (up,dn):
            color += a[:,:,None]*a.conj()[:,None,:]
        for a in (u,r):
            color -= a.conj()[:,:,None]*a[:,None,:]
    # Last family only. Superpotential mu Hu.Hd + yt Q.Hu U - yb Q.Hd D - yl L.Hd E.
    tu = yt*(up*h[:,None]-dn*hp[:,None])
    bd = yb*(dn*d[:,None]-up*dm[:,None])
    le = yl*(l*d-nu*dm)
    v += 2*(at*dot(tu,u)+ab*dot(bd,r)+al*le*e).real
    v += norm(tu)+norm(bd)+norm(le)+yl**2*norm(hd)*norm(e)
    v += norm(yt*u*h[:,None]-yb*r*dm[:,None])+norm(-yt*u*hp[:,None]+yb*r*d[:,None])
    v += norm(mu*dm-yt*dot(dn,u))+norm(-mu*d+yt*dot(up,u))
    v += norm(-mu*h+yb*dot(dn,r)+yl*l*e)+norm(mu*hp-yb*dot(up,r)-yl*nu*e)
    # Completeness of fundamental SU(3) generators with tr(T^a T^b)=delta_ab/2.
    v += g3/4*(norm(color)-np.trace(color,axis1=1,axis2=2).real**2/3)
    return v+g2/8*(z*z+4*abs(off)**2)+gy/8*hyper**2


def hessian(row):
    """Quartic polynomial polarization in real canonical directions."""
    v = background(row)
    origin = potential(row,v[None,:])[0]
    basis = np.vstack([np.eye(49),1j*np.eye(49)])/sqrt(2)
    i,j = np.tril_indices(98,-1)
    rays = np.vstack([basis,basis[i]+basis[j]])
    # Cancel the fourth-order term exactly in the difference formula.
    def energies(scale):
        return potential(row,v+scale*rays)
    step = .1
    a,b,c,d = [energies(q*step) for q in (1,-1,2,-2)]
    grad = (8*(a-b)-(c-d))[:98]/(12*step)
    dd = (16*(a+b-2*origin)-(c+d-2*origin))/(12*step**2)
    mat = np.diag(dd[:98])
    mat[i,j] = mat[j,i] = (dd[98:]-dd[i]-dd[j])/2
    return grad,mat


def analytic_masses(row):
    """Independent D-term and mixing formulas. Each entry is a real mode."""
    x,ew = row["x"],row["ew"]
    gy,g2,_,vu,vd = gauge_vevs(row)
    sw = gy/(g2+gy)
    t,z,a = ew["tan_beta"],ew["mZ2"],ew["mA2"]
    c2 = (1-t*t)/(1+t*t)
    w = z*(1-sw)
    rad = sqrt((a+z)**2-4*a*z*c2*c2)
    values = [0,0,0,(a+z-rad)/2,(a+z+rad)/2,a,a+w,a+w]
    for i in range(3):
        q,u,d,l,e = x[6:11] if i==2 else x[13:18]
        mt,mb,ml = x[3:6]*[vu,vd,vd] if i==2 else (0.,0.,0.)
        values.extend([l+z*c2/2]*2)
        for left,right,charge,t3,mf,mix,count in (
                (q,u,2/3,.5,mt,x[18]-ew["mu"]/t,6),
                (q,d,-1/3,-.5,mb,x[19]-ew["mu"]*t,6),
                (l,e,-1,-.5,ml,x[20]-ew["mu"]*t,2)):
            mll = left+mf**2+(t3-charge*sw)*z*c2
            mrr = right+mf**2+charge*sw*z*c2
            pair = np.linalg.eigvalsh([[mll,mf*mix],[mf*mix,mrr]])
            values.extend(list(pair)*count)
    return np.sort(values)
