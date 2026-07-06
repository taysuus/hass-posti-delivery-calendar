"""Binary sensor platform for the Posti Delivery Calendar integration."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from . import PostiConfigEntry
from .coordinator import PostiDeliveryCoordinator
from .entity import PostiDeliveryEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PostiConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the binary sensor platform."""
    async_add_entities([PostiDeliveryTodaySensor(entry.runtime_data, entry.entry_id)])


class PostiDeliveryTodaySensor(PostiDeliveryEntity, BinarySensorEntity):
    """Binary sensor that is on when today is a mail delivery day."""

    _attr_translation_key = "delivery_today"

    def __init__(
        self, coordinator: PostiDeliveryCoordinator, entry_id: str
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_today"

    async def async_added_to_hass(self) -> None:
        """Register a midnight listener so the state flips on day change."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_time_change(
                self.hass, self._handle_midnight, hour=0, minute=0, second=0
            )
        )

    @callback
    def _handle_midnight(self, now: datetime) -> None:
        """Re-evaluate the state at local midnight."""
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        """Return True if today is a delivery day."""
        return dt_util.now().date() in self.coordinator.data

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return upcoming delivery dates as attributes."""
        today = dt_util.now().date()
        future = [day for day in self.coordinator.data if day > today]
        next_delivery: date | None = min(future, default=None)
        return {
            "next_delivery": next_delivery.isoformat() if next_delivery else None,
            "delivery_dates": [day.isoformat() for day in self.coordinator.data],
        }
