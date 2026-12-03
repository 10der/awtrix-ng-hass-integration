# Home Assistant AWTRIX NG Integration

> [!WARNING]
> **This project is abandoned and no longer maintained.**
> A new integration, **[Awtrix Studio](https://github.com/3615nulsi/ha-awtrix-studio)**, fully covers everything this project does (and more) and is actively developed. Please migrate to it. This repository receives no further features or fixes (last release: v0.2.15).

![release](https://img.shields.io/github/v/release/10der/awtrix-ng-hass-integration)
![issues](https://img.shields.io/github/issues/10der/awtrix-ng-hass-integration)
![code size](https://img.shields.io/github/languages/code-size/10der/awtrix-ng-hass-integration)
![last commit](https://img.shields.io/github/last-commit/10der/awtrix-ng-hass-integration)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate with hassfest and HACS](https://github.com/10der/awtrix-ng-hass-integration/actions/workflows/validate.yml/badge.svg)](https://github.com/10der/awtrix-ng-hass-integration/actions/workflows/validate.yml)

[![Buy me a coffee](https://cdn.buymeacoffee.com/buttons/default-orange.png)](https://www.buymeacoffee.com/10der)

A Home Assistant custom integration for **AWTRIX NG**.

## Features

Supports:

- 🔔 Notifications
- 📱 Pushed Apps
- ⚙️ Device Settings
- 🔄 App Switching
- 🔊 Built-in Sounds
- 🎵 RTTTL Melodies
- 📡 Multi-device Service Calls
- 🏠 Home Assistant Device Entities

> [!IMPORTANT]
> This integration is for **AWTRIX NG**.
>
> When migrating automations from AWTRIX 3, both the Home Assistant service convention and the AWTRIX payload keys must be updated.
>
> See the official migration guide: https://blueforcer.github.io/awtrix-ng/guides/migrating-from-awtrix3/

## Installation

### HACS

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=10der&repository=awtrix-ng-hass-integration&category=Integration)

1. Open HACS.
2. Search for **AWTRIX NG**.
3. Download the integration.
4. Restart Home Assistant.
5. Add the integration from **Settings → Devices & services**.

[![Add Integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=awtrix_ng)

### Manual installation

Copy the entire `custom_components/awtrix_ng/` directory into:

```text
<config>/custom_components/awtrix_ng/
```

Restart Home Assistant and add **AWTRIX NG** from **Settings → Devices & services**.

## Notifications

> [!IMPORTANT]
> As of v0.2.0 the legacy `notify.awtrix_ng` action (targeting devices by
> name via `data.target`) and the YAML `notify: platform: awtrix_ng` config
> are gone. Each AWTRIX device now gets its own notify entity, and
> notifications are sent with the `awtrix_ng.notify` action, targeted by
> device or entity instead.

Each configured AWTRIX NG device exposes a `Notifications` notify entity. Send to it with the `awtrix_ng.notify` action, targeting the device (pick it from the target device selector in the UI, or use its `device_id`):

```yaml
action: awtrix_ng.notify
target:
  device_id: <awtrix device_id>
data:
  message: Garage door has been open for 10 minutes.
```

Notification with additional AWTRIX NG payload fields:

```yaml
action: awtrix_ng.notify
target:
  device_id: <awtrix device_id>
data:
  message: Garage door has been open for 10 minutes.
  data:
    icon: "33655"
    sound: beep
```

Notification playing an RTTTL melody:

```yaml
action: awtrix_ng.notify
target:
  device_id: <awtrix device_id>
data:
  message: Garage door has been open for 10 minutes.
  data:
    soundRtttl: "two_short:d=4,o=5,b=100:16e6,16e6"
```

> [!NOTE]
> Use `soundRtttl`, not `rtttl`, inside notification `data`. AWTRIX NG firmware rejects the whole request on unknown keys, so a bare `rtttl` field is silently dropped. `rtttl` is only valid as a top-level field for the standalone `awtrix_ng.rtttl` action (see [Sounds](#sounds)).

You can also target the notify entity directly (e.g. `notify.<device>_notifications`), including with the built-in `notify.send_message` action:

```yaml
action: notify.send_message
target:
  entity_id: notify.awtrix_bedroom_notifications
data:
  message: Garage door has been open for 10 minutes.
  title: Alert
```

### Layout in default notification settings

`notify.send_message` can only pass `message` and `title`. To use a `layout`, put it into the integration option **Default notification settings**. Strings inside `layout` are Jinja templates with `message` and `title` variables:

```yaml
sound:
  file: 0028_beep-beep
repeat: 2
layout:
  version: 1
  regions:
    - id: icon
      box:
        - 0
        - 0
        - 8
        - 8
      icon: '46505'
    - id: title
      box:
        - 0
        - 0
        - 52
        - 8
      text: '{{ title | default(''HA'', true) }}'
      color: '#FF0000'
    - id: body
      box:
        - 0
        - 8
        - 52
        - 8
      text: '{{ message }}'
      textCase: asTyped
```

With a `layout` the message is not added as top-level `text`. The firmware rejects drawing keys (`text`, `textColor`, `icon`, ...) next to `layout`; set them inside the regions. `repeat`, `sound`, `durationMs`, `hold` and `stack` stay next to it.

> [!IMPORTANT]
> The option form is pre-filled with `textColor`. Delete it when you add a `layout`, otherwise the device rejects the whole notification.

If the device rejects a notification, or a request to it fails, the notify action fails with an error. Use `continue_on_error: true` to carry on with the automation. A device already shown as unavailable is skipped without an error (Home Assistant only logs a warning).

### Persistent notification

```yaml
action: awtrix_ng.notify
target:
  device_id: <awtrix device_id>
data:
  message: Hello!
  data:
    hold: true
```

Dismiss the active notification by sending an empty message:

```yaml
action: awtrix_ng.notify
target:
  device_id: <awtrix device_id>
data:
  message: ""
```

### Device actions

The device also exposes "Send notification to this AWTRIX NG" and "Dismiss notification on this AWTRIX NG" as device actions, so notifications can be added to an automation directly from the device picker without writing YAML.

## Pushed apps

AWTRIX NG uses camelCase payload keys. Durations and lifetimes are specified in milliseconds.

```yaml
action: awtrix_ng.push_app_data
data:
  device_id:
    - YOUR_DEVICE_ID
  name: test
  data:
    text: Hello, AWTRIX NG!
    icon: "87"
    palette: Rainbow
    textColor: palette
    durationMs: 5000
    iconMode: push
    lifetimeMs: 900000
    repeat: 1
```

`device_id` accepts one or multiple AWTRIX NG device IDs.

### Remove a pushed app

For compatibility, this integration treats an empty app body as a request to remove the pushed app:

```yaml
action: awtrix_ng.push_app_data
data:
  device_id:
    - YOUR_DEVICE_ID
  name: test
  data: {}
```

The `data` field may also be omitted because it defaults to an empty object:

```yaml
action: awtrix_ng.push_app_data
data:
  device_id:
    - YOUR_DEVICE_ID
  name: test
```

## Switch to an app

```yaml
action: awtrix_ng.switch_app
data:
  device_id:
    - YOUR_DEVICE_ID
  name: Time
```

## Device settings

The `awtrix_ng.settings` action accepts AWTRIX NG setting names directly. Settings use camelCase.

Common settings include:

| Setting | Description |
|---|---|
| `brightness` | Panel brightness from 0 to 255 |
| `autoBrightness` | Use the light sensor for automatic brightness |
| `autoTransition` | Automatically rotate through apps |
| `appDurationMs` | Default app duration in milliseconds |
| `transitionEffect` | App transition effect |
| `transitionDurationMs` | Transition duration in milliseconds |
| `textColor` | Default text color |
| `timeMode` | Clock layout |
| `timeColor` | Clock text color |
| `volume` | Sound volume |

Example:

```yaml
action: awtrix_ng.settings
data:
  device_id:
    - YOUR_DEVICE_ID
  autoBrightness: false
  brightness: 120
  autoTransition: true
  appDurationMs: 7000
  transitionEffect: Fade
  transitionDurationMs: 1000
  timeMode: 1
  timeColor: "#FFFFFF"
```

Only the supplied settings are changed.

### Read settings

This action supports an optional response:

```yaml
action: awtrix_ng.get_settings
data:
  device_id:
    - YOUR_DEVICE_ID
response_variable: awtrix_settings
```

### Read device information

```yaml
action: awtrix_ng.get_device
data:
  device_id:
    - YOUR_DEVICE_ID
response_variable: awtrix_device
```

## Sounds

### Built-in sound

```yaml
action: awtrix_ng.sound
data:
  device_id:
    - YOUR_DEVICE_ID
  sound: beep
```

### RTTTL melody

```yaml
action: awtrix_ng.rtttl
data:
  device_id:
    - YOUR_DEVICE_ID
  rtttl: "two_short:d=4,o=5,b=100:16e6,16e6"
```

### Text to speech

Speaks text with any Home Assistant TTS engine (any language). The watch downloads the generated mp3 from Home Assistant, so no token is needed. The mp3 must be under 4 MB. If a clip does not play, check `alert.error` in `GET /api/v1/audio` on the watch.

```yaml
action: awtrix_ng.say
data:
  device_id:
    - YOUR_DEVICE_ID
  message: "Привіт"
  engine: tts.openai_tts   # optional, defaults to the Home Assistant default engine
  language: uk             # optional
  options: {}              # optional, engine specific
```

The watch is given the internal Home Assistant URL. If none is configured, the Home Assistant address set on the watch is used.

## Buttons

The integration creates three binary sensors for the device's physical buttons: `..._button_left`, `..._button_select`, `..._button_right`. They turn `on` while the button is held and `off` on release.

These sensors are driven entirely by the AWTRIX button webhook - the device's REST API does not expose momentary button state, so polling alone cannot see a press. To enable them, set the `buttonCallback` field on the AWTRIX device (Settings → System) to:

```text
http://<home-assistant-ip>:8123/api/webhook/Awtrix-WebHook
```

No Home Assistant restart is needed; the webhook is registered as soon as the integration is loaded.

> [!NOTE]
> AWTRIX sends this webhook over plain HTTP only (no HTTPS) and requires Home Assistant to be reachable on the same local network. If `buttonCallback` is left empty, the button sensors stay `off`.
>
> Reference: https://blueforcer.github.io/awtrix-ng/reference/system/?h=webhook#buttons

> [!WARNING]
> **Known security issue:** the webhook ID (`Awtrix-WebHook`) is a fixed string hard-coded in this integration's source, identical for every installation - it is not a per-install secret. Home Assistant webhooks are unauthenticated by design, so anyone who can reach `/api/webhook/Awtrix-WebHook` on your Home Assistant instance (anyone on your LAN, or on the internet if your instance is exposed via port-forwarding, a reverse proxy, or Nabu Casa remote access) can POST forged button-press events, without touching the physical device, and trigger any automation wired to a button press. A fix (a random, per-installation webhook ID) is planned but not yet implemented - track this before relying on button-press automations for anything security-sensitive.

## Automation example

Show the bathroom temperature every five minutes:

```yaml
alias: Bathroom current temperature
description: Show the current bathroom temperature on AWTRIX NG
triggers:
  - trigger: time_pattern
    minutes: "/5"

conditions: []

actions:
  - action: awtrix_ng.push_app_data
    data:
      device_id:
        - YOUR_DEVICE_ID
      name: home_temperature
      data:
        text: "{{ states('sensor.bathroom_current_temperature') }}°"
        icon: "2056"
        durationMs: 5000
        iconMode: push
        lifetimeMs: 900000
        repeat: 1

mode: single
```

## Migrating AWTRIX 3 payloads

Some common payload conversions:

| AWTRIX 3 | AWTRIX NG |
|---|---|
| `color` | `textColor` |
| `rainbow: true` | `palette: Rainbow` and `textColor: palette` |
| `duration: 5` | `durationMs: 5000` |
| `lifetime: 900` | `lifetimeMs: 900000` |
| `pushIcon: 0` | `iconMode: fixed` |
| `pushIcon: 1` | `iconMode: pushOnce` |
| `pushIcon: 2` | `iconMode: push` |
| `scrollSpeed: 50` | `scroll: { speed: 50 }` |
| `noScroll: true` | `scroll: { mode: static }` |
| `progressC` | `progressColor` |
| `progressBC` | `progressTrackColor` |
| `bar` | `barChart` |
| `line` | `lineChart` |
| `rtttl` in notification data | `soundRtttl` |

AWTRIX NG validates payloads strictly. Unknown or obsolete keys cause the whole request to be rejected instead of being silently ignored.

## Notes

- Pushed app names must contain only letters, numbers, `_` or `-` and must be between 1 and 32 characters long.
- AWTRIX NG app payloads use camelCase.
- Time values ending in `Ms` are expressed in milliseconds.
- The integration can target multiple configured devices in one action by placing multiple values in `device_id`.
