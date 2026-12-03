from unittest.mock import AsyncMock

import pytest

from homeassistant.exceptions import HomeAssistantError

from custom_components.awtrix_ng.awtrix_ng_api import (
    AwtrixNgHttpError,
    AwtrixNgTimeoutError,
)

from .test_notify_layout import _entity

async def test_send_message_api_error_is_home_assistant_error(hass):
    entity, api_notify = _entity(hass, {})
    api_notify.side_effect = AwtrixNgHttpError(500, "Internal Server Error")

    with pytest.raises(HomeAssistantError, match="HTTP 500 Internal Server Error"):
        await entity.async_send_message("hi")

    entity._async_record_notification.assert_not_called()


async def test_publish_and_dismiss_errors_are_home_assistant_errors(hass):
    entity, _ = _entity(hass, {})
    entity.coordinator.api.async_dismiss_notification = AsyncMock(
        side_effect=AwtrixNgTimeoutError("Timed out connecting to x")
    )

    with pytest.raises(HomeAssistantError, match="Timed out"):
        await entity.async_publish_message("")


async def test_broken_template_is_home_assistant_error(hass):
    entity, api_notify = _entity(hass, {"layout": {"text": "{{ message "}})

    with pytest.raises(HomeAssistantError, match="invalid template"):
        await entity.async_send_message("hi")

    api_notify.assert_not_awaited()
