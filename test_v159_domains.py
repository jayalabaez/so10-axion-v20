import numpy as np
import pytest

from v159_domains import seeds,run


def test_continuum_seed_and_energy():
    a,b = [seeds(n,.25,159,.3) for n in (24,48)]
    for c,d in zip(a[:2],b[:2]):
        np.testing.assert_allclose(c,d[::2,::2,::2],rtol=0,atol=1.e-14)
    with pytest.raises(ValueError):
        seeds(8,.25,1,.3)
    data = run(.3,n=24)
    assert data["drift"]<1.e-5
    assert min(data["rows"][3][s] for s in ("negative","positive"))>.3
