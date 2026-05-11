# SpyFu MCP — Example Prompts

These are natural-language prompts you can paste into Claude Code or Cursor once the SpyFu MCP is wired up. Each one notes which tool the assistant will pick.

## Competitor scouting

> "Who are the top 10 PPC competitors of getyourguide.com in Italy?"

Tool: `spyfu_top_ppc_competitors` (with `country_code="IT"`)

## Auction analysis

> "Show me everyone bidding on 'colosseum tickets' with their ad copy and position."

Tool: `spyfu_paid_serps`

## Keyword expansion

> "Give me 30 related keywords for 'paris catacombs tickets' in France with CPC and search volume."

Tool: `spyfu_related_keywords` (with `page_size=30`, `country_code="FR"`)

## Kombat — shared keywords

> "What paid keywords do getyourguide.com and viator.com both bid on?"

Tool: `spyfu_kombat` (with `domains=["getyourguide.com", "viator.com"]`)

## Domain audit

> "Pull GetYourGuide's March 2026 monthly ad budget and click count."

Tool: `spyfu_domain_stats_for_date` (with `month=3, year=2026`)

## Ad copy mining

> "Show GetYourGuide's last 20 paid ad variations — title, body, keywords."

Tool: `spyfu_ad_history` (with `page_size=20`)

## Organic intel

> "What are Viator's most valuable organic keywords?"

Tool: `spyfu_most_valuable_keywords`

## Ranking history

> "How has booking.com's organic ranking changed over time?"

Tool: `spyfu_historic_rankings`

## Domain's full paid-keyword list

> "List all keywords Viator is bidding on in Italy."

Tool: `spyfu_domain_paid_keywords` (with `country_code="IT"`)
