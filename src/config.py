from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    model_name: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    max_search_results: int = int(os.getenv("MAX_SEARCH_RESULTS", "5"))

    @property
    def use_openai(self) -> bool:
        return bool(self.openai_api_key)


settings = Settings()
