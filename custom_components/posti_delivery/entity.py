"""Base entity for the Posti Delivery Calendar integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import PostiDeliveryCoordinator


class PostiDeliveryEntity(CoordinatorEntity[PostiDeliveryCoordinator]):
    """Base entity tied to the shared Posti device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PostiDeliveryCoordinator) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"Posti {coordinator.postal_code}",
            manufacturer="Posti",
            entry_type=DeviceEntryType.SERVICE,
        )
