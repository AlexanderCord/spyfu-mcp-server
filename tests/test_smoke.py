"""Live smoke tests against the real SpyFu API.

Skipped by default. To run:
    SPYFU_LIVE=1 SPYFU_API_KEY=<real-key> pytest tests/test_smoke.py -v
"""

import os
import pytest

from spyfu_mcp.client import SpyFuAPI

pytestmark = pytest.mark.skipif(
    not os.environ.get("SPYFU_LIVE"),
    reason="set SPYFU_LIVE=1 with a real SPYFU_API_KEY to run live smoke tests",
)


@pytest.fixture(scope="module")
def api():
    return SpyFuAPI()


def test_live_domain_stats(api):
    result = api.domain_stats("getyourguide.com")
    assert "error" not in result
    assert "results" in result


def test_live_top_competitors(api):
    result = api.top_ppc_competitors("getyourguide.com")
    assert "error" not in result
    assert "results" in result
    assert len(result["results"]) > 0


def test_live_related_keywords(api):
    result = api.related_keywords("paris tickets", page_size=3)
    assert "error" not in result
    assert "results" in result
