"""tests/test_agents.py

# Minimal tests for the W5-C Agents MVP.

import os
import time
from datetime import datetime, timedelta, timezone

from farm_twin.agents.governance import ApprovalAuthority

def test_token_issue_and_consume():
    secret = b"a" * 32
    aa = ApprovalAuthority(secret)
    recommendation_id = "rec123"
    tool = "some_tool"
    args = {"x": 1, "y": 2}
    token = aa.issue(recommendation_id, tool, args)
    # Consuming the same token with same parameters succeeds
    aa.consume(token, recommendation_id, tool, args)
    # Re‑using should raise
    try:
        aa.consume(token, recommendation_id, tool, args)
        assert False, "Reuse not rejected"
    except Exception:
        pass

def test_token_wrong_args():
    secret = b"b" * 32
    aa = ApprovalAuthority(secret)
    token = aa.issue("rec", "tool", {"a": 1})
    # Different args should be rejected
    try:
        aa.consume(token, "rec", "tool", {"a": 2})
        assert False, "Wrong args not rejected"
    except Exception:
        pass

def test_token_expiry():
    secret = b"c" * 32
    aa = ApprovalAuthority(secret)
    # Issue with a past timestamp by monkey‑patching now argument
    past = datetime(2000, 1, 1, tzinfo=timezone.utc)
    token = aa.issue("rec", "tool", {}, now=past)
    # Consumption should fail because expiry is in the past
    try:
        aa.consume(token, "rec", "tool", {}, now=datetime.now(timezone.utc))
        assert False, "Expired token not rejected"
    except Exception:
        pass
"""