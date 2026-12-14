import math
import pytest
from lab_solution import conformal_quantile

def test_finite_sample_order_statistic():
    assert conformal_quantile([1,2,3,4,5,6,7,8,9],.2)==pytest.approx(8.)
    assert conformal_quantile([9,1,4,2],.5)==pytest.approx(4.)
    assert math.isinf(conformal_quantile([1,2,3],.1))

def test_invalid_inputs():
    with pytest.raises(ValueError): conformal_quantile([], .1)
    with pytest.raises(ValueError): conformal_quantile([1,float('nan')],.1)
    with pytest.raises(ValueError): conformal_quantile([1,2], 1.)

