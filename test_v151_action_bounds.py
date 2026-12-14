import mpmath as mp

from test_v151_messenger_escape import model
from v151_action_bounds import bounds, intervals


def test_interval_envelope_and_near_origin_convexity():
    with mp.workdps(60):
        e = model()
        b = bounds(e)
        fine = intervals(e,5)
        assert fine["inner_lambda_upper"]<=b["partition"]["inner_lambda_upper"]
        assert fine["nonnegative_through_r"]>=830
        floor = b["monotone"]["OR_curvature_floor"]-b["monotone"]["other_curvature_bound"]
        for r in [0,e.false,.4,1]:
            assert mp.diff(e.origin,mp.mpf(r),2)>floor>0
        assert b["action_lower_depth_1000"]<b["action_lower_depth_10"]<b["action_lower"]
        for r in [1,30,600,850,1100,1200,1800,2400,e.valid,e.zero-1,e.zero]:
            q = e.minimize_pair(r)
            lam = -4*e.valley(r,q)/(2*(r-e.false)**2+q*q)**2
            assert lam<24/b["action_lower"]


def test_action_scale_and_trial_integrals():
    with mp.workdps(50):
        e = model()
        b = bounds(e)
        for key in ("restored_trial","heavy_only_trial"):
            tr = b[key]
            a,l,r,q = (tr[k] for k in ("inner","outer","center_r","center_q"))
            amp = (r-e.false)/(1-l**-2)
            kinetic = mp.quad(lambda s:4*amp**2/s**3,[1,l])
            if a<1:
                kinetic += mp.quad(lambda s:s**3*q*q/(2*(1-a)**2),[a,1])
            assert mp.almosteq(kinetic,tr["kinetic_over_2pi2"])
            # Independent quadrature in the harmonic shell, splitting at
            # the matching scale. Verify the volume bound including F_N.
            core = a**4*e.valley(r,q,True)/4
            if a<1:
                core += mp.quad(lambda s:s**3*e.valley(r,q*(1-s)/(1-a),True),[a,1])
            split = (l**-2+(e.valid-e.false)/amp)**(-mp.mpf(".5"))
            knots = [1,split,l] if 1<split<l else [1,l]
            vol = core+mp.quad(lambda s:s**3*(e.origin(e.false+amp*(s**-2-l**-2))-e.vf),
                               knots,method="gauss-legendre",maxdegree=6)
            assert vol<-tr["minus_volume_over_2pi2_lower"]
            scale = mp.sqrt(kinetic/(-2*vol))
            virial = 2*mp.pi**2*(scale**2*kinetic+scale**4*vol)
            assert b["action_lower"]<virial<tr["action_upper"]
