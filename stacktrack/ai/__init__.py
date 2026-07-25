"""AI features (roadmap Phase 3): coin recognition, market summaries, fake
listing detection, dealer reputation analysis. Not implemented yet -- this
module only fixes the intended interface so pricing/api code can be written
against it ahead of time.
"""


def coin_recognition(obverse_image: bytes, reverse_image: bytes | None = None) -> dict:
    raise NotImplementedError("Coin recognition is planned for roadmap Phase 3")


def market_summary(prices: dict[str, float]) -> str:
    raise NotImplementedError("AI market summaries are planned for roadmap Phase 3")
