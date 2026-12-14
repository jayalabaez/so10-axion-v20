"""O'Raifeartaigh wall sector coupled to the visible messengers."""

import mpmath as mp


def normal_weights():
    # Scalar weights X,A,B,T,P=X+,N=X-,messenger.
    x,a,b,t,p,n,m = 2,0,2,0,2,-2,1
    operators = [x,x+2*a,a+b,p+2*t,2*m,n+x+2*m]
    fermions = [q-1 for q in (x,a,b,t)]
    if set(operators)!={2} or any(sum(q**j for q in fermions) for j in (1,3)):
        raise ValueError("wall rotation or singlet anomaly failed")
    return operators,fermions


def chiral_masses(radius,h,m,split):
    """Squared masses of the two OR modes in units of f, split=0,+1,-1."""
    trace = 2*m*m+h*h*radius**2+split*h
    determinant = m*m*(m*m+split*h)
    disc = (h*h*radius**2+split*h)**2+4*(m*h*radius)**2
    hi = (trace+mp.sqrt(disc))/2
    return determinant/hi,hi


def cw(x,y,bare,components,h,m,k):
    """Finite one-loop potential divided by f², X/sqrt(f)=x+i y."""
    def kernel(a):
        if a <= 0:
            raise ValueError("tachyonic branch")
        return a*a*(mp.log(a/(m*m))-mp.mpf(3)/2)
    rad = mp.sqrt(x*x+y*y)
    spectra = [sum(kernel(a) for a in chiral_masses(rad,h,m,j)) for j in (1,-1,0)]
    r = (bare+k*x)**2+(k*y)**2
    messenger = kernel(r+k)+kernel(r-k)-2*kernel(r)
    return (spectra[0]+spectra[1]-2*spectra[2]+components*messenger)/(64*mp.pi**2)


def breaking_certificate(fit,kappa="0.04",yukawa="0.60",mass_ratio="2"):
    operators,fermions = normal_weights()
    with mp.workdps(55):
        k,h,m = map(mp.mpf,(kappa,yukawa,mass_ratio))
        if k<=0 or h<=0 or m*m<=h:
            raise ValueError("unstable or decoupled OR sector")
        components = fit["messenger_chiral_components"]
        mass,gm = map(mp.mpf,(fit["messenger_GeV"],fit["gm_GeV"]))
        f = gm*mass/k
        z = mass/mp.sqrt(f)
        if z*z <= k:
            raise ValueError("tachyonic messenger at the target threshold")
        def grad_at_target(x):
            # Select the bare mass such that the mass at the stationary
            # point is the one used in the gauge fit. Differentiate at FIXED bare.
            bare = z-k*x
            return mp.diff(lambda a:cw(a,0,bare,components,h,m,k),x)
        x0 = mp.findroot(grad_at_target,(-mp.mpf("0.1"),-mp.mpf("0.0001")))
        bare = z-k*x0
        energy = lambda x,y:cw(x,y,bare,components,h,m,k)
        grad = [mp.diff(lambda x:energy(x,0),x0),mp.diff(lambda y:energy(x0,y),0)]
        # Real canonical components are sqrt(2) Re, Im X. CP sets the mixed entry to zero.
        curv = [mp.diff(lambda x:energy(x,0),x0,2)/2,mp.diff(lambda y:energy(x0,y),0,2)/2]
        or_min = min(chiral_masses(x0,h,m,-1))
        if max(map(abs,grad)) > mp.mpf("1e-35") or min(*curv,or_min) <= 0:
            raise ValueError("no local one-loop minimum in the breaking sector")
        def num(value):
            return float(mp.nstr(value,11))
        return {
            "kappa":num(k),"h":num(h),"m_over_sqrt_f":num(m),
            "f_GeV2":num(f),"sqrt_f_GeV":num(mp.sqrt(f)),
            "X_GeV":num(x0*mp.sqrt(f)),"bare_mass_GeV":num(bare*mp.sqrt(f)),
            "messenger_fractional_split":num(k/(z*z)),
            "lightest_messenger_GeV":num(mp.sqrt((z*z-k)*f)),
            "lightest_AB_GeV":num(mp.sqrt(or_min*f)),
            "one_loop_X_curvatures_GeV2":[num(c*f) for c in curv],
            "X_real_imag_mass_GeV":[num(mp.sqrt(c*f)) for c in curv],
            "susy_messenger_branch_X_GeV":num(-bare*mp.sqrt(f)/k),
            "CW_over_f_squared":num(energy(x0,0)),
            "normal_monomials":operators,"singlet_fermion_weights":fermions,
            "action":"Write P=X+ and N=X− for the V141 wall fields with w the nonzero reference value of N. Add singlets X,A,B,T and superpotential f X + h X A²/2 + m A B + P T²/2. For each messenger use mass m0+κ X N/w multiplying the invariant bilinear, with a half for a real representation. Use canonical kinetic terms near the working point. X,A,B,T have scalar weights 2,0,2,0. Their fermion weights cancel in the linear and cubic indices. The charged bilinears have weight two. The coefficient f and mass scales are new parameters.",
            "source":"On the zero-messenger branch F_B=0 forces A=0. Then the X derivative is f and cannot vanish. B and T minimize at zero and X is flat at tree level. In the A,B scalar blocks the determinants in units of f² are mhat²(mhat²±h), where mhat=m/sqrt(f). The messenger squared masses are |m0+κ X|²±κ f at N=w. The fit sets κ f/messenger=ΛG. This fixes f conditionally on κ and the fitted messenger mass.",
            "CW":f"Use the Coleman-Weinberg supertrace over the two A,B scalar blocks, their Weyl partners and all {components} complex messenger components, subtracting at the O’Raifeartaigh mass m. Fix the bare messenger mass when differentiating. The two real X curvatures are positive. The tree constant f² is retained as the renormalized breaking energy in the subsequent gravity test, absorbing the small scheme-dependent constant from this loop.",
            "limit":"A charged messenger branch can solve F_X=0 at X=−m0/κ in the frozen-wall limit. The local minimum can therefore be metastable. No decay time, microscopic origin of f or full wall backreaction follows. The heavy P,N fields are held fixed when evaluating the breaking sector.",
        }
