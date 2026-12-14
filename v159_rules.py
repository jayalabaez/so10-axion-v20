"""Allowed wall interactions in the shifted-current trial."""

from v158_matching import TAGS


def ledger():
    # Parity, wall scalar weight, auxiliary mod six, T number.
    tags = {k:(*TAGS[k],0) for k in ("X","A","B","P","C","D","eta","rho","Hd","Hu","Ee","Le","Lt","Nc")}
    # T and E are oppositely charged under the additional number.
    tags.update(T=(*TAGS["T"],1),E=(*TAGS["E"],-1),zeta=(0,0,2,0))
    def charge(word):
        p,w,z,n = map(sum,zip(*(tags[k] for k in word.split())))
        return [p%2,w,z%6,n]
    allowed = ("D C C","D rho","E C T","X A A","A B","A Ee Lt Hd",
               "C Le Hu Nc","eta Lt Hu Nc","zeta X C C","zeta eta B C",
               "P A A","zeta zeta D")
    blocked = ("D T T","E C eta","T Lt Hu Nc","B","X A","X C C","C Lt Hu Nc")
    yes = {key:charge(key) for key in allowed}
    no = {key:charge(key) for key in blocked}
    if any(v!=[0,2,0,0] for v in yes.values()) or any(v==[0,2,0,0] for v in no.values()):
        raise ArithmeticError("operator charge mismatch")
    return dict(tags=tags,allowed=yes,blocked=no,current=charge("zeta C C"))
