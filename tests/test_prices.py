"""Regression tests for the Danish price sensor."""

import asyncio
from datetime import UTC, date, datetime
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from homeassistant import loader
from homeassistant.core import HomeAssistant

from custom_components.fjernvarmepriser import sensor
from custom_components.fjernvarmepriser.prices import load_providers, price_on


def test_catalog():
    for provider in load_providers().values():
        previous = ""
        for tariff in provider["tariffs"]:
            assert previous < tariff["start"] <= tariff["end"]
            assert tariff["dkk_per_mwh"] > 0
            assert tariff["source"].startswith("https://")
            previous = tariff["end"]


def test_galten():
    provider = load_providers()["galten-varmevaerk"]
    value, attrs = price_on(provider, date(2026, 12, 31))
    assert value == 0.46875
    assert attrs["next_price"] == 0.515
    assert attrs["next_change"] == "2027-01-01"
    assert price_on(provider, date(2027, 2, 28))[0] == 0.515
    assert price_on(provider, date(2027, 3, 1))[0] == 0.75
    assert price_on(provider, date(2028, 1, 1))[0] is None


def test_sensor(tmp_path):
    async def run():
        hass = HomeAssistant(str(tmp_path))
        loader.async_setup(hass)
        await loader.async_get_integration(hass, "fjernvarmepriser")
        add = Mock()
        await sensor.async_setup_entry(
            hass, Mock(data={"provider": "galten-varmevaerk"}), add
        )
        entity = add.call_args.args[0][0]
        entity.hass = hass
        entity.entity_id = "sensor.test_heat_price"
        with patch.object(sensor, "async_track_point_in_utc_time") as timer:
            await entity.async_added_to_hass()
            for when, price in [
                ((2026, 12, 31, 22), 0.46875),
                ((2026, 12, 31, 23), 0.515),
                ((2027, 2, 28, 23), 0.75),
                ((2027, 12, 31, 23), None),
            ]:
                timer.call_args.args[1](datetime(*when, tzinfo=UTC))
                assert entity.native_value == price
                assert entity.available == (price is not None)
                assert (
                    timer.call_args.args[2]
                    .astimezone(ZoneInfo("Europe/Copenhagen"))
                    .hour
                    == 0
                )
            assert hass.states.get(entity.entity_id).state == "unavailable"
            await entity.async_remove()
            timer.return_value.assert_called_once()
        await hass.async_stop(force=True)

    asyncio.run(run())
