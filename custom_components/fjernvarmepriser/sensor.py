"""Local district heating price sensor."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.util import dt as dt_util

from .prices import load_providers, price_on


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create one price sensor."""
    key = entry.data["provider"]
    providers = await hass.async_add_executor_job(load_providers)
    zone = await dt_util.async_get_time_zone("Europe/Copenhagen")
    assert zone is not None
    async_add_entities([HeatPrice(key, providers[key], zone)])


class HeatPrice(SensorEntity):
    """Apply Danish tariff dates even if the HA host uses another timezone."""

    _attr_should_poll = False
    _attr_native_unit_of_measurement = "DKK/kWh"
    _attr_icon = "mdi:cash"

    def __init__(self, key: str, provider: dict, zone: ZoneInfo) -> None:
        self._attr_unique_id = f"{key}_heat_price"
        self._attr_name = f"{provider['name']} Fjernvarmepris"
        self._provider = provider
        self._zone = zone

    async def async_added_to_hass(self) -> None:
        """Set the initial value and cancel the outstanding timer on unload."""
        self._refresh(dt_util.utcnow())
        self.async_on_remove(lambda: self._cancel())

    @callback
    def _midnight(self, now: datetime) -> None:
        self._refresh(now)
        self.async_write_ha_state()

    def _refresh(self, now: datetime) -> None:
        today = now.astimezone(self._zone).date()
        self._attr_native_value, self._attr_extra_state_attributes = price_on(
            self._provider, today
        )
        self._attr_available = self._attr_native_value is not None
        midnight = datetime.combine(today + timedelta(days=1), time.min, self._zone)
        self._cancel = async_track_point_in_utc_time(
            self.hass, self._midnight, dt_util.as_utc(midnight)
        )
