import mpmath as mp

from v146_supergravity import TUNE,X
from v148_fixed_vacuum import response
from v150_joint_response import spurion
from v158_vacuum import Model,DIM
from v158_spectrum import DEFAULT


def test_zero_current_recovers_calibrated_hidden_action():
    with mp.workdps(90):
        model = Model()
        m = model.m
        model.u = 0
        y = model.y+[mp.mpf(0)]*6
        old = model.y+[m.fixed]
        eta = mp.mpf("1e12")/m.f**2
        ell,ell2 = spurion(m,old)
        jet = model.energy(y,DEFAULT)
        grad,h = jet.blocks(DIM)
        check = response(m,old,model.reference)
        assert abs(jet.v)<mp.mpf("1e-45")
        assert mp.norm(grad[:TUNE]-check["grad"]-eta*model.vis["dz"]*ell)<mp.mpf("1e-54")
        assert mp.norm(h[:TUNE,:TUNE]-check["hessian"]-eta*model.vis["dz"]*ell2)<mp.mpf("1e-40")
        metric = model.metric(y,DEFAULT)[:TUNE,:TUNE]
        assert mp.norm(m.frame(old).T*metric*m.frame(old)-mp.eye(TUNE))<mp.mpf("1e-72")


def test_independent_inverse_metric_and_full_curvature():
    with mp.workdps(90):
        model = Model()
        model.heavy_ratio = mp.mpf(".001")
        model.Q = 10000
        y,_ = model.stationary(DEFAULT)
        m = model.m
        # Compare to a bare current at constant log moduli.
        def kahler(t):
            x = (y[X]+t)*mp.sqrt(m.f)
            c = y[TUNE]+2*t*mp.sqrt(m.f)
            r = m.logs(y[:TUNE]+[m.fixed])[0][0]+m.weights[X]*y[X]**2
            vals = [c]+y[TUNE+1:]
            return -mp.log(r-(abs(x)**2+model.heavy_current(abs(x)**2)[0]+
                       sum((1+k*abs(x)**2/m.M**2)*abs(v)**2 for k,v in zip((*DEFAULT,0,0),vals)))/m.planck**2)
        g = model.metric(y,DEFAULT)
        direct = sum(mp.diff(lambda t:kahler(axis*t),0,2) for axis in (1,mp.j))/4
        weight = g[X,X]+4*mp.sqrt(m.f)*g[X,TUNE]+4*m.f*g[TUNE,TUNE]
        assert abs(direct/weight-1)<mp.mpf("1e-55")
        # Recompute first derivatives on a neighboring real solution path.
        p = mp.matrix(DIM,1)
        p[TUNE],p[TUNE+1],p[TUNE+2],p[X] = 1,-2,3,mp.mpf("1e-13")
        h = model.energy(y,DEFAULT).blocks(DIM)[1]
        eps = mp.mpf("1e-6")
        def value(t):
            z = [q+t*k for q,k in zip(y,p)]
            return model.energy(z,DEFAULT).v
        sec = (value(eps)+value(-eps)-2*value(0))/eps**2
        assert abs(sec/mp.fdot(p,h*p)-1)<mp.mpf("1e-15")
