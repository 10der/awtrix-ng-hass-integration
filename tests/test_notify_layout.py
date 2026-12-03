from unittest.mock import AsyncMock, MagicMock

from custom_components.awtrix_ng.notify import AwtrixNotifyEntity


def _entity(hass, defaults):
    coordinator = MagicMock()
    coordinator.hass = hass
    coordinator.data = {"uid": "awtrix_test"}
    coordinator.options = {"default_alert_settings": defaults}
    coordinator.api.async_notify = AsyncMock()
    entity = AwtrixNotifyEntity(coordinator)
    entity._async_record_notification = MagicMock()
    return entity, coordinator.api.async_notify


def _defaults():
    return {
        "repeat": 2,
        "layout": {
            "version": 1,
            "regions": [
                {"id": "title", "box": [0, 0, 52, 8], "text": "{{ title | default('HA', true) }}"},
                {"id": "body", "box": [0, 8, 52, 8], "text": "{{ message }}"},
            ],
        },
    }


async def test_layout_defaults_are_rendered_without_top_level_text(hass):
    defaults = _defaults()
    entity, api_notify = _entity(hass, defaults)

    await entity.async_send_message("123", title="Door")

    payload = api_notify.await_args.args[0]
    assert "text" not in payload
    assert payload["repeat"] == 2
    assert payload["layout"]["version"] == 1
    assert payload["layout"]["regions"][0] == {"id": "title", "box": [0, 0, 52, 8], "text": "Door"}
    assert payload["layout"]["regions"][1]["text"] == "123"
    assert defaults == _defaults()  # options stay unrendered for the next message


async def test_missing_title_and_template_like_message(hass):
    entity, api_notify = _entity(hass, _defaults())

    await entity.async_send_message("{{ 1 + 1 }}")

    regions = api_notify.await_args.args[0]["layout"]["regions"]
    assert regions[0]["text"] == "HA"
    assert regions[1]["text"] == "{{ 1 + 1 }}"


async def test_without_layout_message_is_top_level_text(hass):
    entity, api_notify = _entity(hass, {"repeat": 2})

    await entity.async_send_message("hi", title="ignored")

    assert api_notify.await_args.args[0] == {"repeat": 2, "text": "hi"}


async def test_explicit_layout_data_is_not_rendered_and_gets_no_text(hass):
    entity, api_notify = _entity(hass, {})
    layout = {"version": 1, "regions": [{"id": "a", "box": [0, 0, 52, 16], "text": "{{ x }}"}]}

    await entity.async_publish_message("hi", data={"layout": layout})

    assert api_notify.await_args.args[0] == {"layout": layout}


async def test_empty_message_dismisses_even_with_broken_template(hass):
    entity, api_notify = _entity(hass, {"layout": {"text": "{{ message "}})
    entity.coordinator.api.async_dismiss_notification = AsyncMock()

    await entity.async_send_message("")

    entity.coordinator.api.async_dismiss_notification.assert_awaited_once()
    api_notify.assert_not_awaited()
