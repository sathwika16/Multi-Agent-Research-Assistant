from __future__ import annotations

from typing import Any

from ddgs import DDGS

from ..config import settings


class SearchTool:
    def __init__(self) -> None:
        self.max_results = settings.max_search_results

    def search(self, query: str) -> list[dict[str, Any]]:
        try:
            with DDGS() as ddgs:
                return list(ddgs.text(query, max_results=self.max_results))
        except Exception as exc:
            return [
                {
                    "title": "Search failed",
                    "href": "",
                    "body": f"Error while searching: {exc}",
                }
            ]


search_tool = SearchTool()
