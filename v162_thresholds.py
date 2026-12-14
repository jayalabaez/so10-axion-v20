"""Frozen particle thresholds and the cost of breaking the clock rescaling."""

import mpmath as mp
import numpy as np

import susy_v150_visible_and_hidden_stability_audit as ref
import v150_higgs_response as loop


def real(value):
    return mp.mpf(str(value))


def top():
    """Rebuild V150's leading top/Q3/U3 one-loop term in GeV units."""
    flow = ref.soft.fit(ref.inputs()["refitted_inputs"]["fit"],loop=True)
    matrix,fermion = loop.matrices(flow,np.zeros(10))
    scalars = [real(v)*10**6 for v in np.linalg.eigvalsh(matrix)]
    top2 = real(fermion[0,0])*10**6
    if min(scalars+[top2])<=0:
        raise ArithmeticError("nonpositive eigenvalue")
    def value(Q):
        def kernel(t):
            return t*t*(mp.log(t/Q**2)-mp.mpf("1.5"))
        return 3*(mp.fsum(kernel(t) for t in scalars)-2*kernel(top2))/(32*mp.pi**2)
    terms = [value(q) for q in (5000,10000,20000)]
    slope = -3*(mp.fsum(t*t for t in scalars)-2*top2**2)/(16*mp.pi**2)
    if (abs((terms[-1]-terms[0])/mp.log(4)/slope-1)>real("1e-70") or
            abs(terms[1]/(real(loop.spectral_loop(flow)[0])*10**12)-1)>real("1e-12")):
        raise ArithmeticError("V150 determinant or scale check failed")
    return dict(scalar_squared_GeV2=scalars,top_squared_GeV2=top2,
                scales_GeV=[5000,10000,20000],values_GeV4=terms,
                slope_GeV4=slope)


def response(name,rho,target,b):
    """Use a log velocity and never exponentiate the huge displacement."""
    ratio = rho/target
    s = (1-ratio)/(2*b)
    residual = ratio+2*b*s-1
    if abs(residual)>real("1e-44"):
        raise ArithmeticError("lost precision in cancellation")
    # For K = -B(s + epsilon*s^2/2) the exact J=0 root has
    # |u^2-1| = |epsilon*(1-ratio)/(b-epsilon)|.
    bound = b/(1+abs(1-ratio))
    return dict(name=name,energy_GeV4=rho,ratio=ratio,log10_speed=s/mp.log(10),
                epsilon_positive_for_unit_response=bound,
                minimum_efolds_for_density_drop=abs(ratio)/(6*b))


def gaussian(n,sigma):
    """Finite-dimensional check of the measure assumption, not a QFT regulator."""
    if n<1:
        raise ValueError("empty mode set")
    x = np.linspace(.8,1.2,n)
    mat = np.diag(1+x*x)+np.ones((n,n))*.03
    factor = np.exp(sigma)
    flat = .5*(np.linalg.slogdet(mat/(factor**2))[1]-np.linalg.slogdet(mat)[1])
    invariant = flat+np.log(x*factor).sum()-np.log(x).sum()
    if abs(invariant)>1.e-10 or abs(flat+n*sigma)>1.e-10:
        raise ArithmeticError("measure mismatch")
    return dict(modes=n,sigma=sigma,flat_log_action=flat,
                weighted_log_action=invariant)


def audit(v161,v150):
    with mp.workdps(152):
        target = real(v161["reference_Lambda_GeV4"])
        b,F = real(".5"),real("2.435e18")
        h = mp.sqrt(target/(3*F**2))
        B = 2*b*target
        particles = top()
        compact = v150["fixed_momenta"]
        examples = [("Top and scalar partners",particles["values_GeV4"][1]),
                    ("V150 winding",real(v150["top_stop_joint"]["winding_GeV4"])),
                    ("Wall sector 0",real(compact[0]["energy_GeV4"])),
                    ("Wall sector -1",real(compact[1]["energy_GeV4"]))]
        rows = [response(name,value,target,b) for name,value in examples]
        if (compact[0]["fixed_sector"]!=0 or compact[1]["fixed_sector"]!=-1
                or rows[2]["ratio"]<=1.e80 or rows[3]["ratio"]>=-1.e80):
            raise ArithmeticError("compact controls changed")
        # Linear thresholds at the three subtraction scales translate s.
        speed_slopes = [-x/B for x in particles["values_GeV4"]]
        if abs((speed_slopes[-1]-speed_slopes[0])/mp.log(4)*B/particles["slope_GeV4"]+1)>real("1e-70"):
            raise ArithmeticError("translation check failed")
        return dict(reference_GeV4=target,beta=b,planck_GeV=F,h_GeV=h,B_GeV4=B,
                    C_GeV3=B/(3*h),top=particles,rows=rows,gaussian=gaussian(12,.7),
                    speed_translations=speed_slopes)
