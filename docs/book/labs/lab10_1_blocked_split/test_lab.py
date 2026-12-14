import numpy as np
import pytest
from lab_solution import split_seasons

def test_whole_groups_and_repeatable():
    seasons=np.repeat(np.arange(8),3)
    a,b=split_seasons(seasons,.25,17); c,d=split_seasons(seasons,.25,17)
    assert np.array_equal(a,c) and np.array_equal(b,d)
    assert set(seasons[a]).isdisjoint(set(seasons[b]))
    assert len(a)>0 and len(b)>0

def test_invalid_fraction_and_single_season():
    with pytest.raises(ValueError): split_seasons([1,2],1.0,0)
    with pytest.raises(ValueError): split_seasons([1,1],.5,0)
