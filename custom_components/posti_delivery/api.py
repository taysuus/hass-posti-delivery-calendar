"""API client for the Posti mail delivery API."""

from __future__ import annotations

from datetime import date

import aiohttp

from .const import API_URL


class PostiApiError(Exception):
    """Error communicating with the Posti API."""


class PostiInvalidPostalCode(PostiApiError):
    """The postal code is unknown to the Posti API."""


class PostiApiClient:
    """Thin client for the Posti mail delivery day API."""

    def __init__(self, session: aiohttp.ClientSession, postal_code: str) -> None:
        """Initialize the client with a shared aiohttp session."""
        self._session = session
        self._postal_code = postal_code

    async def async_get_delivery_dates(self) -> list[date]:
        """Fetch upcoming mail delivery dates for the postal code."""
        try:
            async with self._session.get(
                API_URL,
                params={"q": self._postal_code},
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                response.raise_for_status()
                data = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise PostiApiError(f"Error fetching delivery dates: {err}") from err

        if not isinstance(data, list):
            raise PostiApiError(f"Unexpected response from Posti API: {data!r}")

        for entry in data:
            if isinstance(entry, dict) and entry.get("postalCode") == self._postal_code:
                try:
                    return sorted(
                        date.fromisoformat(day)
                        for day in entry.get("deliveryDates", [])
                    )
                except (TypeError, ValueError) as err:
                    raise PostiApiError(
                        f"Could not parse delivery dates: {err}"
                    ) from err

        raise PostiInvalidPostalCode(
            f"No delivery data for postal code {self._postal_code}"
        )
