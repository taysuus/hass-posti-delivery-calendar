"""Data update coordinator for the Posti Delivery Calendar integration."""

from __future__ import annotations

import logging
from datetime import date

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PostiApiClient, PostiApiError
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class PostiDeliveryCoordinator(DataUpdateCoordinator[list[date]]):
    """Coordinator that polls the Posti API for delivery dates."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: PostiApiClient,
        postal_code: str,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {postal_code}",
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        self.postal_code = postal_code

    async def _async_update_data(self) -> list[date]:
        """Fetch delivery dates from the Posti API."""
        try:
            return await self.client.async_get_delivery_dates()
        except PostiApiError as err:
            raise UpdateFailed(str(err)) from err
