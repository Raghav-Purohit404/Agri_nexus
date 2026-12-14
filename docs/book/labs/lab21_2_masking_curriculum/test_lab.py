import pytest
from lab_solution import keep_probability
def test_endpoints_monotonic_and_bounds():
 x=[keep_probability(e,11) for e in range(11)];assert x[0]==.95 and x[-1]==.4 and all(0<=v<=1 for v in x) and all(a>=b for a,b in zip(x,x[1:]))
def test_invalid_schedule():
 with pytest.raises(ValueError): keep_probability(11,11)
 with pytest.raises(ValueError): keep_probability(0,5,.2,.8)
