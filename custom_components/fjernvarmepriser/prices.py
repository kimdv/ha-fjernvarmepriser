"""Local VAT-inclusive tariffs. Both dates are inclusive."""

import json
from datetime import date
from pathlib import Path


def load_providers() -> dict:
    """Read the bundled catalog in an executor."""
    return json.loads(
        Path(__file__).with_name("providers.json").read_text(encoding="utf-8")
    )


def price_on(provider: dict, day: date) -> tuple[float | None, dict]:
    """Return DKK/kWh and metadata without extending expired tariffs."""
    today = day.isoformat()
    attrs = {"provider": provider["name"], "cvr": provider["cvr"], "vat_included": True}
    value = None
    for rate in provider["tariffs"]:
        if rate["start"] > today:
            attrs.update(
                next_price=rate["dkk_per_mwh"] / 1000, next_change=rate["start"]
            )
            break
        if today <= rate["end"]:
            value = rate["dkk_per_mwh"] / 1000
            attrs.update(
                valid_from=rate["start"], valid_to=rate["end"], source=rate["source"]
            )
    return value, attrs
