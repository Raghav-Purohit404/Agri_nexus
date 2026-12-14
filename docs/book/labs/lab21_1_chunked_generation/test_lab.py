import pytest
from lab_solution import generate_chunk
def test_reproducible_and_indexed():
 a,h=generate_chunk(10,8,42);b,g=generate_chunk(10,8,42);assert a==b and h==g and [r['index'] for r in a]==list(range(10,18));assert len(set(r['index'] for r in a+generate_chunk(18,3,42)[0]))==11
def test_seed_and_range():
 assert generate_chunk(0,4,1)[1]!=generate_chunk(0,4,2)[1]
 with pytest.raises(ValueError): generate_chunk(-1,2,1)
