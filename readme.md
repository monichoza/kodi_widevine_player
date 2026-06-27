# Widevine MPD Player - Kodi Plugin

A Kodi plugin that plays MPEG-DASH (MPD) streams with Widevine DRM using `inputstream.adaptive`.

## Features

- Play Widevine-encrypted MPD streams
- Programmatic Widevine key configuration directly in code
- Interactive key configuration via GUI
- Settings UI for MPD URL and license server configuration

## Installation

1. Copy the `plugin.video.widevine_mpd` folder to your Kodi addons directory:
   - **Linux/macOS**: `~/.kodi/addons/`
   - **Windows**: `%APPDATA%\Kodi\addons\`
   - **Android**: `/sdcard/.kodi/addons/` or via Kodi file manager

2. Enable the addon in Kodi:
   - Go to Settings → Add-ons → My add-ons → Video add-ons
   - Enable "Widevine MPD Player"

3. Install inputstream.adaptive if not already installed:
   - Go to Settings → Add-ons → My add-ons → VideoPlayer InputStream
   - Enable "InputStream Adaptive"

## Configuration

### Option 1: Programmatic Keys (in code)

Edit `plugin.py` and set your Widevine keys in the `get_programmatic_keys()` function:

```python
HARDCODED_KEYS = [
    ("0123456789abcdef0123456789abcdef", "fedcba9876543210fedcba9876543210"),
]
```

Then enable "Use Programmatic Keys" in the addon settings.

### Option 2: Interactive Configuration

1. Launch the addon
2. Select "Configure Widevine Keys"
3. Enter the number of keys and provide Key ID / Key pairs (32 hex characters each)

### Option 3: License Server

Configure a Widevine license server URL in settings. The default is:
```
https://cwip-shaka-proxy.appspot.com/no_auth
```

## Usage

1. Launch the addon from the Videos → Add-ons menu
2. Select "Play MPD Stream"
3. Enter your MPD URL when prompted (or configure it in settings)
4. The stream will play with Widevine DRM

## Widevine PSSH Format

The plugin builds Widevine PSSH boxes programmatically with the following structure:

```
[4 bytes: size][4 bytes: 'pssh'][1 byte: version][3 bytes: flags]
[16 bytes: Widevine system ID]
[4 bytes: key count]
[key data: for each key - 2 bytes length + key_id + 2 bytes length + key]
[4 bytes: data size]
[data: key data]
```

The PSSH is then base64-encoded and passed to inputstream.adaptive using the `$KS$` format.

## Requirements

- Kodi 19 (Matrix) or later
- inputstream.adaptive addon
- Widevine CDM (Widevine is supported by inputstream.adaptive on Android, Windows, macOS, and some Linux distributions)

## File Structure

```
plugin.video.widevine_mpd/
├── addon.xml           # Addon metadata
├── plugin.py           # Main plugin code
└── resources/
    ├── settings.xml    # Settings definitions
    └── icon.png        # Addon icon
```

## Notes

- Widevine keys are content-specific. You need valid keys for the content you're trying to decrypt.
- This plugin is intended for development and testing purposes.
- For production use, always obtain Widevine keys through proper licensing channels.