import numpy as np
import pytest
from lab_solution import run_toy_protocols
def callbacks():
 return (lambda rng:rng.normal(size=2),lambda t,r:t+r.normal(size=2),lambda t,x:np.mean((x-t)**2))
def test_determinism_and_guardrail():
 c=callbacks();a=run_toy_protocols(*c,seed=4);b=run_toy_protocols(*callbacks(),seed=4);assert a==b and a['status']=='TESTED_SYNTHETIC_ONLY' and 'promotion' not in a;assert a['prior_sha256']!=run_toy_protocols(*callbacks(),seed=5)['prior_sha256']
def test_failure_propagates():
 c=callbacks();c=(c[0],lambda *args:(_ for _ in ()).throw(RuntimeError('stop')),c[2])
 with pytest.raises(RuntimeError): run_toy_protocols(*c,seed=1)
