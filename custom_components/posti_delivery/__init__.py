"""The Posti Delivery Calendar integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import PostiApiClient
from .const import CONF_POSTAL_CODE
from .coordinator import PostiDeliveryCoordinator

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.CALENDAR]

PostiConfigEntry = ConfigEntry[PostiDeliveryCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: PostiConfigEntry) -> bool:
    """Set up Posti Delivery Calendar from a config entry."""
    postal_code: str = entry.data[CONF_POSTAL_CODE]
    client = PostiApiClient(async_get_clientsession(hass), postal_code)
    coordinator = PostiDeliveryCoordinator(hass, entry, client, postal_code)

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PostiConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
