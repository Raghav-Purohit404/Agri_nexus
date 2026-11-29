"""tests/test_dummy_agents.py

A trivial sanity test to ensure the agents package is importable.
"""

def test_import_agents():
    import farm_twin.agents
    assert hasattr(farm_twin.agents, "tools")
    assert hasattr(farm_twin.agents, "state")
    assert hasattr(farm_twin.agents, "governance")
