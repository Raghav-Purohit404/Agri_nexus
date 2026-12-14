import pytest
from lab_solution import update_multiplier

def test_precision_weighted_multiplier_update():
    mean,var=update_multiplier([10,20,30],[11,19,33],prior_mean=1,prior_sd=.2,ratio_sd=.1)
    assert mean == pytest.approx(1.0461538461538462)
    assert var == pytest.approx(1/325)
    assert var < .2**2

def test_no_data_returns_prior_and_invalid_data_rejected():
    assert update_multiplier([],[] ,prior_mean=1.1,prior_sd=.3,ratio_sd=.1)==pytest.approx((1.1,.09))
    with pytest.raises(ValueError): update_multiplier([0],[3])
    with pytest.raises(ValueError): update_multiplier([1],[2,3])
    with pytest.raises(ValueError): update_multiplier([1],[2],prior_sd=0)
