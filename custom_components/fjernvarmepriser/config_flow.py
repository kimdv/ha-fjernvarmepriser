"""Select a district heating supplier."""

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from . import DOMAIN
from .prices import load_providers


class HeatingFlow(ConfigFlow, domain=DOMAIN):
    """Allow one entry per supplier."""

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        """Show the available suppliers."""
        providers = await self.hass.async_add_executor_job(load_providers)
        names = {key: item["name"] for key, item in providers.items()}
        if user_input and (key := user_input["provider"]) in names:
            await self.async_set_unique_id(key)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=names[key], data={"provider": key})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("provider"): vol.In(names)}),
        )
