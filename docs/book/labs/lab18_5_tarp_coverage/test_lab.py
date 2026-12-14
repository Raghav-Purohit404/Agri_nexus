import numpy as np
import pytest
from lab_solution import central_coverage,tarp_ranks
def test_coverage_and_distance_ranks():
 truth=np.array([[0.],[1.]]);draws=np.array([[[-1.],[0.],[1.]],[[0.],[1.],[2.]]]);assert central_coverage(truth,draws,.5)==pytest.approx(1.)
 anchors=np.array([[2.],[2.]]);r=tarp_ranks(truth,draws,anchors);assert r.shape==(2,) and np.all((r>=0)&(r<=1));assert r[0]>.5
def test_bad_level_rejected():
 with pytest.raises(ValueError): central_coverage([[0]],[[[0]]],1)
