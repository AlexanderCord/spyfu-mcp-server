"""SpyFu MCP server. Exposes 10 SpyFu API endpoints as MCP tools.

Entry point: `spyfu-mcp` (declared in pyproject.toml).
Transport: stdio (the standard for local MCP servers).
"""

from typing import Any

from mcp.server.fastmcp import FastMCP

from spyfu_mcp.client import SpyFuAPI


def build_server() -> FastMCP:
    """Create and configure the FastMCP server with all SpyFu tools registered."""
    mcp = FastMCP("spyfu")
    api = SpyFuAPI()

    @mcp.tool()
    def spyfu_domain_stats(domain: str, country_code: str | None = None) -> dict[str, Any]:
        """Get all-time monthly PPC stats for a domain (budget, paid clicks, keywords, avg ad rank).

        Example use: "How much does GetYourGuide spend on Google Ads per month?"
        """
        return api.domain_stats(domain, country_code=country_code)

    @mcp.tool()
    def spyfu_domain_stats_for_date(
        domain: str, month: int, year: int, country_code: str | None = None
    ) -> dict[str, Any]:
        """Get a domain's PPC stats for a specific month (month: 1-12, year: e.g. 2026).

        Example use: "Show GYG's March 2026 monthly ad spend."
        """
        return api.domain_stats_for_date(domain, month, year, country_code=country_code)

    @mcp.tool()
    def spyfu_ad_history(
        domain: str,
        starting_row: int = 1,
        page_size: int = 20,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get historical ad creatives for a domain — title, body, position, keywords per ad.

        Example use: "Show me Viator's last 20 paid ad variations."
        """
        return api.ad_history(
            domain,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_top_ppc_competitors(domain: str, country_code: str | None = None) -> dict[str, Any]:
        """Get top PPC competitors for a domain, ranked by common keyword overlap.

        Example use: "Who are GetYourGuide's biggest paid-search competitors?"
        """
        return api.top_ppc_competitors(domain, country_code=country_code)

    @mcp.tool()
    def spyfu_paid_serps(
        query: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get every domain bidding on a specific keyword, with their ad copy and SERP position.

        Example use: "Who's bidding on 'colosseum tickets' and what do their ads say?"
        """
        return api.paid_serps(
            query,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_domain_paid_keywords(
        domain: str,
        starting_row: int = 1,
        page_size: int = 100,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get every paid keyword a domain is currently bidding on.

        Example use: "List all keywords Viator is bidding on in Italy."
        """
        return api.domain_paid_keywords(
            domain,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_kombat(
        domains: list[str],
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get keywords that multiple domains compete on in paid search (Kombat). Requires 2+ domains.

        Example use: "What keywords do GYG and Viator both bid on?"
        """
        if len(domains) < 2:
            raise ValueError("spyfu_kombat requires at least 2 domains")
        return api.competing_ppc_keywords(
            domains,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_related_keywords(
        query: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get keywords related to a seed query, with search volume, CPC, and distinct paid competitors.

        Example use: "Give me 30 keywords related to 'paris catacombs tickets' with CPC and volume."
        """
        return api.related_keywords(
            query,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_most_valuable_keywords(
        domain: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get a domain's most valuable organic (SEO) keywords by estimated traffic value.

        Example use: "What are Viator's top organic keywords?"
        """
        return api.most_valuable_keywords(
            domain,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    @mcp.tool()
    def spyfu_historic_rankings(
        domain: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        """Get historic organic SERP ranking changes for a domain.

        Example use: "How has booking.com's organic ranking changed over time?"
        """
        return api.historic_rankings(
            domain,
            starting_row=starting_row,
            page_size=page_size,
            country_code=country_code,
        )

    return mcp


def main() -> None:
    """Console script entry point — runs the MCP server over stdio."""
    build_server().run()


if __name__ == "__main__":
    main()
