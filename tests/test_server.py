import pytest
from unittest.mock import MagicMock

from spyfu_mcp import server as server_mod


EXPECTED_TOOLS = {
    "spyfu_domain_stats",
    "spyfu_domain_stats_for_date",
    "spyfu_ad_history",
    "spyfu_top_ppc_competitors",
    "spyfu_paid_serps",
    "spyfu_domain_paid_keywords",
    "spyfu_kombat",
    "spyfu_related_keywords",
    "spyfu_most_valuable_keywords",
    "spyfu_historic_rankings",
}


@pytest.fixture
def fake_env(monkeypatch):
    monkeypatch.setenv("SPYFU_API_KEY", "test-key-server")


@pytest.fixture
def stub_api(monkeypatch, fake_env):
    """Replace SpyFuAPI with a MagicMock; return the instance the server uses."""
    instance = MagicMock()
    instance.domain_stats.return_value = {"results": [{"monthlyBudget": 1000}]}
    instance.domain_stats_for_date.return_value = {"results": []}
    instance.ad_history.return_value = {"results": []}
    instance.top_ppc_competitors.return_value = {"ppcCompetitors": []}
    instance.paid_serps.return_value = {"results": []}
    instance.domain_paid_keywords.return_value = {"results": []}
    instance.competing_ppc_keywords.return_value = {"results": []}
    instance.related_keywords.return_value = {"results": []}
    instance.most_valuable_keywords.return_value = {"results": []}
    instance.historic_rankings.return_value = {"results": []}
    monkeypatch.setattr(server_mod, "SpyFuAPI", lambda: instance)
    return instance


@pytest.mark.asyncio
async def test_all_tools_registered(stub_api):
    mcp = server_mod.build_server()
    tools = await mcp.list_tools()
    names = {t.name for t in tools}
    assert names == EXPECTED_TOOLS


@pytest.mark.asyncio
async def test_domain_stats_tool_calls_client(stub_api):
    mcp = server_mod.build_server()
    await mcp.call_tool("spyfu_domain_stats", {"domain": "gyg.com"})
    stub_api.domain_stats.assert_called_once_with("gyg.com", country_code=None)


@pytest.mark.asyncio
async def test_domain_stats_for_date_tool(stub_api):
    mcp = server_mod.build_server()
    await mcp.call_tool(
        "spyfu_domain_stats_for_date",
        {"domain": "gyg.com", "month": 3, "year": 2026},
    )
    stub_api.domain_stats_for_date.assert_called_once_with(
        "gyg.com", 3, 2026, country_code=None
    )


@pytest.mark.asyncio
async def test_kombat_tool_passes_domains_list(stub_api):
    mcp = server_mod.build_server()
    await mcp.call_tool("spyfu_kombat", {"domains": ["a.com", "b.com"]})
    stub_api.competing_ppc_keywords.assert_called_once()
    call = stub_api.competing_ppc_keywords.call_args
    assert call.args[0] == ["a.com", "b.com"]


@pytest.mark.asyncio
async def test_kombat_rejects_single_domain(stub_api):
    mcp = server_mod.build_server()
    with pytest.raises(Exception):
        await mcp.call_tool("spyfu_kombat", {"domains": ["only.com"]})


@pytest.mark.asyncio
async def test_country_code_override_passed_through(stub_api):
    mcp = server_mod.build_server()
    await mcp.call_tool(
        "spyfu_domain_stats", {"domain": "gyg.com", "country_code": "IT"}
    )
    stub_api.domain_stats.assert_called_once_with("gyg.com", country_code="IT")


@pytest.mark.asyncio
async def test_related_keywords_tool(stub_api):
    mcp = server_mod.build_server()
    await mcp.call_tool(
        "spyfu_related_keywords", {"query": "paris tickets", "page_size": 20}
    )
    stub_api.related_keywords.assert_called_once_with(
        "paris tickets", starting_row=1, page_size=20, country_code=None
    )
