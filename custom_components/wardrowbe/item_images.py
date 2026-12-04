"""Load the photo for a new Wardrowbe item from a local file or a URL."""

from __future__ import annotations

import os
from collections.abc import Mapping
from ipaddress import ip_address
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import urlsplit

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from yarl import URL

from .api import WardrowbeApiError, WardrowbeClient
from .const import (
    ATTR_BRAND,
    ATTR_IMAGE_PATH,
    ATTR_IMAGE_URL,
    ATTR_NAME,
    ATTR_NOTES,
    ATTR_PRIMARY_COLOR,
    ATTR_SKIP_AI,
    ATTR_TYPE,
)

# What Wardrowbe accepts for a new item. It rejects other types and anything
# over 20 MB, so both are checked here before uploading.
IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".heic": "image/heic",
    ".heif": "image/heif",
}
_EXTENSIONS = {content_type: ext for ext, content_type in reversed(IMAGE_TYPES.items())}
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
_DOWNLOAD_TIMEOUT = 60
_MAX_REDIRECTS = 5
_REDIRECTS = {301, 302, 303, 307, 308}
# What aiohttp reports when a server sends no Content-Type, and the generic
# types servers often use for images.
_GENERIC_TYPES = {"application/octet-stream", "binary/octet-stream"}

# (body, filename, content type)
type Image = tuple[bytes, str, str]


def _unsupported(source: str) -> ServiceValidationError:
    return ServiceValidationError(
        f"{source} is not a JPEG, PNG, WebP or HEIC image, which Wardrowbe requires"
    )


def _too_large(source: str) -> ServiceValidationError:
    return ServiceValidationError(f"{source} is larger than Wardrowbe's 20 MB limit")


async def async_read_image_file(hass: HomeAssistant, path: str) -> Image:
    content_type = IMAGE_TYPES.get(os.path.splitext(path)[1].lower())
    if content_type is None:
        raise _unsupported(path)

    def _read() -> bytes:
        # is_allowed_path resolves symlinks on disk, so it runs here too.
        if not hass.config.is_allowed_path(path):
            raise ServiceValidationError(
                f"{path} is not in a folder listed in allowlist_external_dirs"
            )
        try:
            with open(path, "rb") as fh:
                return fh.read(MAX_UPLOAD_BYTES + 1)
        except OSError as err:
            raise ServiceValidationError(f"Cannot read {path}: {err}") from err

    body = await hass.async_add_executor_job(_read)
    if len(body) > MAX_UPLOAD_BYTES:
        raise _too_large(path)
    return body, os.path.basename(path), content_type


async def _async_check_url(hass: HomeAssistant, url: str) -> None:
    """Refuse a URL on the local network unless allowlist_external_urls lists it.

    The URL can come from an LLM, so without this a prompt injection could make
    Home Assistant fetch from the LAN and upload what it gets to Wardrowbe.
    """
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ServiceValidationError(f"{url} is not an http or https URL")
    if hass.config.is_allowed_external_url(url):
        return
    try:
        addresses = [ip_address(parts.hostname)]
    except ValueError:
        try:
            infos = await hass.loop.getaddrinfo(parts.hostname, None)
        except OSError as err:
            raise HomeAssistantError(f"Downloading {url} failed: {err}") from err
        addresses = [ip_address(info[4][0]) for info in infos]
    if not all(address.is_global for address in addresses):
        raise ServiceValidationError(
            f"{url} is on your local network; list it in allowlist_external_urls to allow it"
        )


async def async_download_image(hass: HomeAssistant, url: str) -> Image:
    session = async_get_clientsession(hass)
    timeout = aiohttp.ClientTimeout(total=_DOWNLOAD_TIMEOUT)
    try:
        # Redirects are followed by hand so every hop gets checked.
        for _ in range(_MAX_REDIRECTS + 1):
            await _async_check_url(hass, url)
            async with session.get(url, timeout=timeout, allow_redirects=False) as resp:
                if resp.status in _REDIRECTS and (location := resp.headers.get("Location")):
                    url = str(URL(url).join(URL(location)))
                    continue
                if resp.status != 200:
                    raise HomeAssistantError(f"Downloading {url} failed: HTTP {resp.status}")
                url_path = PurePosixPath(urlsplit(url).path)
                # Servers often send images as application/octet-stream, so fall
                # back to the extension in the URL. Any other type (an HTML
                # login page, say) is not an image.
                if resp.content_type in _EXTENSIONS:
                    content_type: str | None = resp.content_type
                elif resp.content_type in _GENERIC_TYPES:
                    content_type = IMAGE_TYPES.get(url_path.suffix.lower())
                else:
                    content_type = None
                if content_type is None:
                    raise _unsupported(url)
                body = bytearray()
                async for chunk in resp.content.iter_chunked(64 * 1024):
                    body.extend(chunk)
                    if len(body) > MAX_UPLOAD_BYTES:
                        raise _too_large(url)
                # Wardrowbe reads the format from the file name, so it must
                # match the type.
                filename = f"{url_path.stem or 'image'}{_EXTENSIONS[content_type]}"
                return bytes(body), filename, content_type
    except (aiohttp.ClientError, TimeoutError) as err:
        raise HomeAssistantError(f"Downloading {url} failed: {err}") from err
    raise HomeAssistantError(f"Downloading {url} failed: too many redirects")



# Sent to Wardrowbe under the same names as its add-item form fields.
_FORM_FIELDS = (ATTR_TYPE, ATTR_NAME, ATTR_BRAND, ATTR_PRIMARY_COLOR, ATTR_NOTES)


async def async_add_item(
    hass: HomeAssistant, client: WardrowbeClient, data: Mapping[str, Any]
) -> dict[str, Any]:
    """Upload the photo at data's image_path or image_url as a new item."""
    if path := data.get(ATTR_IMAGE_PATH):
        image, filename, content_type = await async_read_image_file(hass, path)
    else:
        image, filename, content_type = await async_download_image(hass, data[ATTR_IMAGE_URL])
    fields = {attr: str(data[attr]) for attr in _FORM_FIELDS if data.get(attr)}
    if data.get(ATTR_SKIP_AI) is not None:
        fields[ATTR_SKIP_AI] = "true" if data[ATTR_SKIP_AI] else "false"
    try:
        return await client.async_create_item(image, filename, content_type, fields)
    except WardrowbeApiError as err:
        if err.status == 409:
            raise ServiceValidationError(f"This photo is already in your wardrobe: {err}") from err
        raise HomeAssistantError(f"Adding the item failed: {err}") from err
