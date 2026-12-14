"""Check the wall metric, the Newton derivatives and the radiative chart."""

import mpmath as mp
import pytest

import susy_v146_supergravity_cancellation_audit as parent
from v145_wall_breaking import breaking_certificate
from v146_supergravity import TUNE, X, derivatives
from v147_wall_geometry import WallModel, QuarkThreshold, evaluate, longitudinal, solve


def example():
    trial = parent.inputs()["solution"]["fit"]
    return dict(fit=trial,breaking=breaking_certificate(trial,kappa=".2"))


def test_log_metric_and_heisenberg_translation():
    with mp.workdps(65):
        for site in (0,1):
            m = WallModel(example(),site=site)
            y = m.start()
            y[2] = mp.mpf(".002")
            y[3] = mp.mpf("-.004")
            r,k = m.logs(y)
            p = mp.matrix([m.weights[i]*y[i] for i in range(TUNE)])
            p[site] = -1/m.lengths[site]
            metric = mp.diag(m.weights[:TUNE])/r[site]+p*p.T/r[site]**2
            other = 1-site
            metric[other,other] = 1/(r[other]*m.lengths[other])**2
            e = m.frame(y)
            assert mp.norm(e.T*metric*e-mp.eye(TUNE))<mp.mpf("1e-60")
            # The isometry of k is broken by the fixed superpotential.
            t = mp.mpc(".01",".012")
            before = derivatives(m.terms,y)[0]
            y[site] += m.lengths[site]*(mp.conj(t)*y[2]+abs(t)**2/2)
            y[2] += t
            assert mp.almosteq(m.logs(y)[1],k)
            assert abs(derivatives(m.terms,y)[0]-before)>mp.mpf("1e-5")
            y[site] = -2*m.lengths[site]
            with pytest.raises(ValueError):
                m.logs(y)


def test_directional_derivatives_and_canonical_eigenvalues():
    with mp.workdps(89):
        model = example()
        m = WallModel(model,alpha=(.5,-.5),site=1)
        y,s,_,_ = solve(m,digits=55)
        for threshold in (False,True):
            if threshold:
                m = QuarkThreshold(model,alpha=(.5,-.5),site=1)
                y,s,_,_ = solve(m,initial=m.from_tree(y),digits=55)
            for sign,unit in ((1,1),(-1,mp.j)):
                values,basis = mp.eigsy(longitudinal(m,y,s,sign))
                for p in (0,1,4,16):
                    direction = list(m.frame(y)*basis[:,p])+[0]
                    def path(t):
                        return m.energy([v+unit*t*dv for v,dv in zip(y,direction,strict=True)])
                    actual = mp.diff(path,0,2)*(m.f/m.planck)**2/2
                    assert mp.almosteq(actual,values[p],rel_eps=mp.mpf("1e-43"))
            # Off shell, test the adjustable coefficient as well as the fields.
            z = y.copy()
            z[TUNE] += mp.mpf(".02")
            z[X] += mp.mpf(".1")
            direct = lambda t:m.energy(z[:TUNE]+[z[TUNE]+t])*mp.exp(-m.logs(z)[1])
            assert mp.almosteq(mp.diff(direct,0),evaluate(m,z)["du"][TUNE],
                               rel_eps=mp.mpf("1e-58"))


def test_threshold_reproduces_the_chiral_log_and_diagonal_metric():
    with mp.workdps(70):
        for n in (2,3):
            m = mp.mpc(".007",".0002")/n
            k = lambda a:abs(m*(m**(-a))/(1-a))**2
            assert mp.almosteq(mp.diff(k,0),abs(m)**2*(2-mp.log(abs(m)**2)))
            # Twice the complex derivative is not the real-axis derivative.
            metric = (mp.diff(lambda t:k_at(m+t),0,2)+mp.diff(lambda t:k_at(m+t*mp.j),0,2))/4
            assert mp.almosteq(metric,-mp.log(abs(m)**2))


def k_at(x):
    return abs(x)**2*(2-mp.log(abs(x)**2))
