"""SpyFu API client.

Ported from scripts/spyfu_api.py in the tw3-main repo. Differences:
- API key MUST come from SPYFU_API_KEY env var (no hardcoded fallback)
- Uses httpx instead of urllib
- HTTP errors return a structured dict instead of printing + None
"""

import os
import time
from typing import Any

import httpx

BASE_URL = "https://api.spyfu.com/apis"
DEFAULT_COUNTRY = "US"
RATE_LIMIT_SECONDS = 0.5
REQUEST_TIMEOUT = 30.0


class SpyFuAPI:
    def __init__(self, api_key: str | None = None, country_code: str | None = None) -> None:
        self.api_key = api_key or os.environ.get("SPYFU_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "SPYFU_API_KEY environment variable is required. "
                "Get a key at https://www.spyfu.com/api and set it before starting the server."
            )
        self.country_code = country_code or os.environ.get("SPYFU_COUNTRY_CODE") or DEFAULT_COUNTRY
        self._last_request_time = 0.0
        self._client = httpx.Client(timeout=REQUEST_TIMEOUT)

    def _request(self, path: str, params: dict[str, Any], country_code: str | None = None) -> dict[str, Any]:
        elapsed = time.time() - self._last_request_time
        if elapsed < RATE_LIMIT_SECONDS:
            time.sleep(RATE_LIMIT_SECONDS - elapsed)

        params = dict(params)
        params["api_key"] = self.api_key
        params["countryCode"] = country_code or self.country_code

        self._last_request_time = time.time()
        try:
            resp = self._client.get(f"{BASE_URL}/{path}", params=params)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            body = e.response.text
            try:
                err_body = e.response.json()
                return {
                    "error": {
                        "status": e.response.status_code,
                        "title": err_body.get("title", ""),
                        "detail": err_body,
                    }
                }
            except Exception:
                return {
                    "error": {
                        "status": e.response.status_code,
                        "title": "HTTP error",
                        "detail": body[:500],
                    }
                }
        except Exception as e:
            return {"error": {"status": 0, "title": "Request failed", "detail": str(e)}}

    def domain_stats(self, domain: str, country_code: str | None = None) -> dict[str, Any]:
        return self._request(
            "domain_stats_api/v2/getAllDomainStats",
            {"domain": domain},
            country_code,
        )

    def domain_stats_for_date(
        self, domain: str, month: int, year: int, country_code: str | None = None
    ) -> dict[str, Any]:
        return self._request(
            "domain_stats_api/v2/getDomainStatsForExactDate",
            {"domain": domain, "month": month, "year": year},
            country_code,
        )

    def ad_history(
        self,
        domain: str,
        starting_row: int = 1,
        page_size: int = 20,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "cloud_ad_history_api/v2/domain/getDomainAdHistory",
            {"domain": domain, "startingRow": starting_row, "pageSize": page_size},
            country_code,
        )

    def top_ppc_competitors(self, domain: str, country_code: str | None = None) -> dict[str, Any]:
        return self._request(
            "competitors_api/v2/ppc/getTopCompetitors",
            {"domain": domain},
            country_code,
        )

    def paid_serps(
        self,
        query: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "serp_api/v2/ppc/getPaidSerps",
            {"query": query, "startingRow": starting_row, "pageSize": page_size},
            country_code,
        )

    def domain_paid_keywords(
        self,
        domain: str,
        starting_row: int = 1,
        page_size: int = 100,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "url_api/v2/domain/getUrlKeywords",
            {
                "domain": domain,
                "startingRow": starting_row,
                "pageSize": page_size,
                "isOrganic": "false",
            },
            country_code,
        )

    def competing_ppc_keywords(
        self,
        domains: list[str],
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "keyword_api/v2/kombat/getCompetingPpcKeywords",
            {
                "includeDomainsCsv": ",".join(domains),
                "startingRow": starting_row,
                "pageSize": page_size,
            },
            country_code,
        )

    def related_keywords(
        self,
        query: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "keyword_api/v2/related/getRelatedKeywords",
            {"query": query, "startingRow": starting_row, "pageSize": page_size},
            country_code,
        )

    def most_valuable_keywords(
        self,
        domain: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "serp_api/v2/seo/getMostValuableKeywords",
            {"domain": domain, "startingRow": starting_row, "pageSize": page_size},
            country_code,
        )

    def historic_rankings(
        self,
        domain: str,
        starting_row: int = 1,
        page_size: int = 50,
        country_code: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "organic_history_api/v2/historic/getHistoricRankingsForDomain",
            {"domain": domain, "startingRow": starting_row, "pageSize": page_size},
            country_code,
        )
