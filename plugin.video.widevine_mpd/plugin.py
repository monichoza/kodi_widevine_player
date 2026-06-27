import xbmcgui
import xbmcplugin
import xbmcaddon
import base64
import struct
import sys
import os
import json

# Addon configuration
ADDON = xbmcaddon.Addon()
ADDON_ID = ADDON.getAddonInfo('id')
ADDON_NAME = ADDON.getAddonInfo('name')
ADDON_PATH = ADDON.getAddonInfo('path')

# Widevine system ID
WIDEVINE_SYSTEM_ID = bytes.fromhex('edef8ba979d64acea3c227d1ebece83d')

# Base URLs for Widevine license servers
DEFAULT_LICENSE_SERVER = "https://cwip-shaka-proxy.appspot.com/no_auth"


def get_mpd_url():
    """Get MPD URL from settings or prompt user."""
    mpd_url = ADDON.getSettingString('mpd_url')
    if not mpd_url:
        keyboard = xbmcgui.Dialog().input(
            'Enter MPD URL',
            type=xbmcgui.INPUT_ALPHANUM
        )
        if keyboard:
            mpd_url = keyboard
            ADDON.setSettingString('mpd_url', mpd_url)
        else:
            return None
    return mpd_url


def build_widevine_pssh(keys):
    """
    Build Widevine PSSH box with embedded keys.
    
    Args:
        keys: List of tuples (key_id_hex, key_hex)
    
    Returns:
        Base64-encoded PSSH string
    """
    if not keys:
        return None
    
    key_data = b''
    for key_id, key in keys:
        key_id_bytes = bytes.fromhex(key_id)
        key_bytes = bytes.fromhex(key)
        key_data += struct.pack('>H', len(key_id_bytes)) + key_id_bytes
        key_data += struct.pack('>H', len(key_bytes)) + key_bytes
    
    pssh_data = WIDEVINE_SYSTEM_ID
    pssh_data += struct.pack('>I', len(keys))
    pssh_data += key_data
    pssh_data += struct.pack('>I', len(key_data))
    pssh_data += key_data
    
    pssh_box = b'pssh'
    pssh_box += struct.pack('>B', 1)
    pssh_box += struct.pack('>I', 0)
    pssh_box += pssh_data
    
    full_pssh = struct.pack('>I', len(pssh_box) + 4) + pssh_box
    return base64.b64encode(full_pssh).decode('ascii')


def get_programmatic_keys():
    """
    Get Widevine keys configured programmatically in code.
    
    REPLACE THE EXAMPLE KEYS BELOW WITH YOUR ACTUAL WIDEVINE KEYS.
    
    Keys format: List of (key_id_hex, key_hex) tuples
    - Key ID: 32 hex characters (16 bytes)
    - Key: 32 hex characters (16 bytes)
    """
    # === CONFIGURE YOUR WIDEVINE KEYS HERE ===
    # Format: (key_id, key)
    # Example: ("0123456789abcdef0123456789abcdef", "fedcba9876543210fedcba9876543210")
    
    # Option 1: Hardcoded keys in code
    HARDCODED_KEYS = [
        # ("your_key_id_here", "your_key_here"),
    ]
    
    # Option 2: Keys from settings (if configured)
    keys_str = ADDON.getSettingString('widevine_keys')
    if keys_str:
        keys = []
        for pair in keys_str.split('|'):
            if ':' in pair:
                parts = pair.split(':', 1)
                if len(parts) == 2:
                    keys.append((parts[0].strip().lower(), parts[1].strip().lower()))
        if keys:
            return keys
    
    return HARDCODED_KEYS


def get_license_type():
    """Get Widevine license type."""
    return ADDON.getSettingString('license_type') or 'com.widevine.alpha'


def get_license_key():
    """
    Get the license key URL or programmatic keys configuration.
    
    Uses inputstream.adaptive's $KS$ format for static keys.
    """
    use_programmatic = ADDON.getSettingBool('use_programmatic_keys')
    
    if use_programmatic:
        keys = get_programmatic_keys()
        if keys:
            pssh = build_widevine_pssh(keys)
            if pssh:
                return f"$KS|{pssh}$"
    
    # Fall back to license server
    license_url = ADDON.getSettingString('license_url')
    return license_url if license_url else DEFAULT_LICENSE_SERVER


def play_mpd_stream(mpd_url):
    """Play an MPD stream with Widevine DRM."""
    if not mpd_url:
        xbmcgui.Dialog().ok(ADDON_NAME, 'No MPD URL provided.')
        return
    
    listitem = xbmcgui.ListItem(label='Widevine MPD Stream')
    
    # Configure inputstream.adaptive
    listitem.setProperty('inputstream.adaptive.manifest_type', 'mpd')
    listitem.setProperty('inputstream.adaptive.manifest_update_parameter', 'full')
    
    # Set license configuration
    license_type = get_license_type()
    license_key = get_license_key()
    
    listitem.setProperty('inputstream.adaptive.license_type', license_type)
    listitem.setProperty('inputstream.adaptive.license_key', license_key)
    
    # Set programmatic keys if enabled
    use_programmatic = ADDON.getSettingBool('use_programmatic_keys')
    if use_programmatic:
        keys = get_programmatic_keys()
        if keys:
            pssh = build_widevine_pssh(keys)
            if pssh:
                listitem.setProperty('inputstream.adaptive.pssh', pssh)
                listitem.setProperty('inputstream.adaptive.content_protection', 'widevine')
    
    listitem.setInfo('video', {
        'title': 'Widevine MPD Stream',
        'plot': 'Playing Widevine encrypted content via inputstream.adaptive'
    })
    
    xbmcplugin.setResolvedUrl(
        handle=int(sys.argv[1]),
        succeeded=True,
        listitem=listitem
    )


def show_settings():
    """Show addon settings dialog."""
    ADDON.openSettings()


def main_menu():
    """Display the main menu."""
    # Add play menu item
    play_item = xbmcgui.ListItem(label='Play MPD Stream')
    play_item.setInfo('video', {'title': 'Play MPD Stream'})
    xbmcplugin.addDirectoryItem(
        handle=int(sys.argv[1]),
        url=f'{sys.argv[0]}?action=play',
        listitem=play_item,
        isFolder=False
    )
    
    # Add settings menu item
    settings_item = xbmcgui.ListItem(label='Settings')
    settings_item.setInfo('video', {'title': 'Settings'})
    xbmcplugin.addDirectoryItem(
        handle=int(sys.argv[1]),
        url=f'{sys.argv[0]}?action=settings',
        listitem=settings_item,
        isFolder=False
    )
    
    # Add configure keys menu item
    keys_item = xbmcgui.ListItem(label='Configure Widevine Keys')
    keys_item.setInfo('video', {'title': 'Configure Widevine Keys'})
    xbmcplugin.addDirectoryItem(
        handle=int(sys.argv[1]),
        url=f'{sys.argv[0]}?action=configure_keys',
        listitem=keys_item,
        isFolder=False
    )
    
    xbmcplugin.endOfDirectory(int(sys.argv[1]))


def configure_keys_interactive():
    """Interactively configure Widevine keys."""
    dialog = xbmcgui.Dialog()
    
    # Get key count
    num_keys = dialog.numeric(0, 'Number of keys (1-10)', '1')
    if not num_keys:
        return
    
    try:
        num_keys = int(num_keys)
    except ValueError:
        dialog.ok(ADDON_NAME, 'Invalid number.')
        return
    
    keys = []
    for i in range(min(num_keys, 10)):
        # Get key ID (32 hex characters = 16 bytes)
        key_id = dialog.input(
            f'Key ID #{i+1} (32 hex chars)',
            type=xbmcgui.INPUT_ALPHANUM
        )
        if not key_id:
            continue
        
        # Get key (32 hex characters = 16 bytes)
        key = dialog.input(
            f'Key #{i+1} (32 hex chars)',
            type=xbmcgui.INPUT_ALPHANUM
        )
        if not key:
            continue
        
        # Validate hex strings
        if len(key_id) != 32 or len(key) != 32:
            dialog.ok(ADDON_NAME, 'Key ID and Key must be 32 hex characters each.')
            continue
        
        try:
            bytes.fromhex(key_id)
            bytes.fromhex(key)
            keys.append((key_id.lower(), key.lower()))
        except ValueError:
            dialog.ok(ADDON_NAME, 'Invalid hex string.')
            continue
    
    if keys:
        # Store keys in settings (as JSON-like string)
        keys_str = '|'.join([f'{kid}:{k}' for kid, k in keys])
        ADDON.setSettingString('widevine_keys', keys_str)
        dialog.ok(ADDON_NAME, f'Configured {len(keys)} Widevine key(s).')
    else:
        dialog.ok(ADDON_NAME, 'No keys configured.')


def get_configured_keys():
    """Get Widevine keys from settings."""
    keys_str = ADDON.getSettingString('widevine_keys')
    if not keys_str:
        return []
    
    keys = []
    for pair in keys_str.split('|'):
        if ':' in pair:
            parts = pair.split(':', 1)
            if len(parts) == 2:
                keys.append((parts[0], parts[1]))
    return keys


def get_license_key_with_configured_keys():
    """
    Get license key with keys configured in settings.
    
    Uses inputstream.adaptive's key selection format with $KS$ markers.
    """
    keys = get_configured_keys()
    
    if not keys:
        # Fall back to default license server
        return DEFAULT_LICENSE_SERVER
    
    import struct
    
    # Widevine system ID
    system_id = bytes.fromhex('edef8ba979d64acea3c227d1ebece83d')
    
    # Build key data
    key_data = b''
    for key_id, key in keys:
        key_id_bytes = bytes.fromhex(key_id)
        key_bytes = bytes.fromhex(key)
        key_data += struct.pack('>H', len(key_id_bytes)) + key_id_bytes
        key_data += struct.pack('>H', len(key_bytes)) + key_bytes
    
    # Build PSSH
    pssh_data = system_id
    pssh_data += struct.pack('>I', len(keys))
    pssh_data += key_data
    pssh_data += struct.pack('>I', len(key_data))
    pssh_data += key_data
    
    pssh_box = b'pssh'
    pssh_box += struct.pack('>B', 1)
    pssh_box += struct.pack('>I', 0)
    pssh_box += pssh_data
    
    full_pssh = struct.pack('>I', len(pssh_box) + 4) + pssh_box
    pssh_b64 = base64.b64encode(full_pssh).decode('ascii')
    
    return f"$KS|{pssh_b64}$"


def router(paramstring):
    """Route actions based on parameters."""
    import urllib.parse
    
    params = urllib.parse.parse_qs(paramstring)
    action = params.get('action', ['menu'])[0]
    
    if action == 'play':
        mpd_url = get_mpd_url()
        if mpd_url:
            play_mpd_stream(mpd_url)
    elif action == 'settings':
        show_settings()
    elif action == 'configure_keys':
        configure_keys_interactive()
    else:
        main_menu()


if __name__ == '__main__':
    router(sys.argv[2][1:] if len(sys.argv) > 2 and sys.argv[2].startswith('?') else '')