"""Config flow for the Posti Delivery Calendar integration."""

from __future__ import annotations

import re
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import PostiApiClient, PostiApiError, PostiInvalidPostalCode
from .const import CONF_POSTAL_CODE, DOMAIN

POSTAL_CODE_PATTERN = re.compile(r"^\d{5}$")

STEP_USER_DATA_SCHEMA = vol.Schema({vol.Required(CONF_POSTAL_CODE): str})


class PostiDeliveryConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Posti Delivery Calendar."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            postal_code = user_input[CONF_POSTAL_CODE].strip()

            if not POSTAL_CODE_PATTERN.match(postal_code):
                errors["base"] = "invalid_postal_code"
            else:
                await self.async_set_unique_id(postal_code)
                self._abort_if_unique_id_configured()

                client = PostiApiClient(
                    async_get_clientsession(self.hass), postal_code
                )
                try:
                    await client.async_get_delivery_dates()
                except PostiInvalidPostalCode:
                    errors["base"] = "invalid_postal_code"
                except PostiApiError:
                    errors["base"] = "cannot_connect"
                else:
                    return self.async_create_entry(
                        title=f"Posti {postal_code}",
                        data={CONF_POSTAL_CODE: postal_code},
                    )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )
