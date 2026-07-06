"""Constants for the Posti Delivery Calendar integration."""

from datetime import timedelta

DOMAIN = "posti_delivery"

API_URL = "https://www.posti.fi/maildelivery-api-proxy/"

CONF_POSTAL_CODE = "postal_code"

UPDATE_INTERVAL = timedelta(hours=6)
