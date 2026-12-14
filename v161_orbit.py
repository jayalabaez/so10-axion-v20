"""A holomorphic mass rotation with the V159 parity and Dirac data."""

import mpmath as mp

from v160_visible import inputs,real,trace


def mixing(fit):
    # Build a unitary matrix before rounding. V156 stores sin² and delta.
    i,j,k = map(real,fit["sine_squared"])
    a,b,c = map(mp.sqrt,(i,j,k))
    d,e,f = map(mp.sqrt,(1-i,1-j,1-k))
    phase = mp.exp(mp.j*mp.pi*real(fit["delta_input_degrees"])/180)
    return mp.matrix([[d*e,a*e,b/phase],
                      [-a*f-d*c*b*phase,d*f-a*c*b*phase,c*e],
                      [a*c-d*f*b*phase,-d*c-a*f*b*phase,f*e]])


def norm2(m):
    return trace(m*m.H)


def project():
    return mp.diag([0,0,1])


def matrix_exp(J,t):
    # J³ = -J for a normalized plane rotation.
    return mp.eye(3)+mp.sin(t)*J+(1-mp.cos(t))*(J*J)


class Rotation:
    def __init__(self,inputs,j):
        if j not in (0,1,2):
            raise ValueError("choose the state initially aligned with tau")
        U,m = inputs["Ustar"],inputs["masses"]
        w = U[:,j]*mp.conj(U[2,j])/abs(U[2,j])
        theta = mp.acos(mp.re(w[2]))
        if not 0<theta<mp.pi/2:
            raise ValueError("the mixed plane is undefined")
        J = mp.matrix(3)
        for i in range(2):
            J[i,2] = w[i]/mp.sin(theta)
            J[2,i] = -mp.conj(J[i,2])
        self.index,self.J,self.theta = j,J,theta
        self.start = matrix_exp(J,-theta)*U
        self.diag = mp.diag(m)
        self.initial = self.start*self.diag*self.start.H
        P = 2*project()-mp.eye(3)
        if (mp.norm(J.H+J)+mp.norm(J**3+J)+mp.norm(P*J*P+J)>mp.mpf("1e-75")
                or mp.norm(P*self.initial*P-self.initial)>mp.mpf("1e-80")):
            raise ArithmeticError("not a parity-odd generator")

    def mass(self,c):
        # c=C/u. Use the holomorphic inverse even at complex c.
        return matrix_exp(self.J,self.theta*c)*self.initial*matrix_exp(self.J,-self.theta*c)

    def weights(self,c):
        row = (matrix_exp(self.J,self.theta*c)*self.start)[2,:]
        return [abs(row[i])**2 for i in range(3)]


def setup(v159,v158,v156,data):
    L,z,old = inputs(v159,v158,v156,data)
    f = v156["flavor"]
    Ustar = mixing(f).conjugate()
    masses = [real(v)*mp.mpf("1e-9") for v in f["masses_eV"]]
    fixed = Ustar*mp.diag(masses)*Ustar.H
    original = old[0]+old[1]
    err = mp.norm(fixed*fixed.H-original*original.H)/norm2(original)
    if err>mp.mpf("2e-8") or L[0,0]!=L[1,1] or L[0,0]<=L[2,2]:
        raise ArithmeticError("Dirac data or soft ordering changed")
    return dict(Ustar=Ustar,masses=masses,endpoint=fixed,L=L,z=z,
                a=L[0,0],b=L[2,2],vu=real(f["vu_GeV"]),
                u=real(v158["vacuum"]["u_GeV"]),gram_error=err,
                M=real(v158["vacuum"]["M_GeV"]),eta=real(v158["vacuum"]["eta"]))


def check(inputs):
    P = 2*project()-mp.eye(3)
    H = inputs["endpoint"]**2
    U = inputs["Ustar"]
    rows = []
    for j in range(3):
        rot = Rotation(inputs,j)
        if mp.norm(rot.mass(1)-inputs["endpoint"])>mp.mpf("1e-80"):
            raise ArithmeticError("missed the target matrix")
        worst = mp.mpf(0)
        for c in (0,mp.mpf(".27"),mp.mpf(".71"),1):
            m = rot.mass(c)
            worst = max(worst,mp.norm(P*m*P-rot.mass(-c)),
                        mp.norm(m-m.H),max(abs(u-v) for u,v in zip(mp.eighe(m,eigvals_only=True),inputs["masses"])))
        if worst>mp.mpf("1e-75"):
            raise ArithmeticError("failed to preserve the spectrum")
        leading = rot.theta*(rot.J*rot.initial-rot.initial*rot.J)
        rows.append(dict(tau_state=j+1,angle=rot.theta,
                         odd_linear_max=max(map(abs,leading))*inputs["M"]/(inputs["vu"]*inputs["u"]),
                         even_constant_max=max(map(abs,rot.initial))/(inputs["vu"]*inputs["eta"]),
                         tau_moment_change_GeV2=mp.re(H[2,2])-inputs["masses"][j]**2))
    return dict(angles=rows,gram_error=inputs["gram_error"],
                tau_weights=[abs(U[2,j])**2 for j in range(3)],
                masses_eV=[x*10**9 for x in inputs["masses"]],
                Jarlskog=mp.im(U[0,0].conjugate()*U[1,1].conjugate()*U[0,1]*U[1,0]))
