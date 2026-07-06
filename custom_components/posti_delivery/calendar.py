"""Calendar platform for the Posti Delivery Calendar integration."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import PostiConfigEntry
from .coordinator import PostiDeliveryCoordinator
from .entity import PostiDeliveryEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PostiConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the calendar platform."""
    async_add_entities([PostiDeliveryCalendar(entry.runtime_data, entry.entry_id)])


class PostiDeliveryCalendar(PostiDeliveryEntity, CalendarEntity):
    """Calendar with an all-day event on each mail delivery day."""

    _attr_translation_key = "delivery_days"

    def __init__(
        self, coordinator: PostiDeliveryCoordinator, entry_id: str
    ) -> None:
        """Initialize the calendar entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_calendar"

    def _make_event(self, day: date) -> CalendarEvent:
        """Build an all-day calendar event for a delivery day."""
        return CalendarEvent(
            summary="Mail delivery",
            start=day,
            end=day + timedelta(days=1),
        )

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next upcoming delivery event."""
        today = dt_util.now().date()
        upcoming = [day for day in self.coordinator.data if day >= today]
        if not upcoming:
            return None
        return self._make_event(min(upcoming))

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Return delivery events within a datetime range."""
        start = dt_util.as_local(start_date).date()
        end = dt_util.as_local(end_date).date()
        return [
            self._make_event(day)
            for day in self.coordinator.data
            if start <= day <= end
        ]
