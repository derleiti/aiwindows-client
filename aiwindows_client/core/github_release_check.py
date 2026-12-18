"""GitHub release availability for the Windows installer; never download or run code."""

import json
import re
import time
from dataclasses import dataclass

import httpx

_RELEASE_API = "https://api.github.com/repos/derleiti/aiwindows-client/releases/latest"
_RELEASE_PAGE = "https://github.com/derleiti/aiwindows-client/releases/tag/"
_VERSION = re.compile(r"(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})")
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_MAX_METADATA = 256 * 1024


@dataclass(frozen=True)
class ReleaseCheck:
    status: str
    version: str = ""
    url: str = ""


def _version(value):
    match = _VERSION.fullmatch(value) if isinstance(value, str) else None
    return tuple(map(int, match.groups())) if match else None


def select_release(data, current_version: str) -> ReleaseCheck:
    """Offer only a newer stable release with the expected Windows installer."""
    current = _version(current_version)
    if current is None or not isinstance(data, dict):
        return ReleaseCheck("unavailable")
    tag = data.get("tag_name")
    if not isinstance(tag, str) or not tag.startswith("v"):
        return ReleaseCheck("unavailable")
    candidate = _version(tag[1:])
    if candidate is None or data.get("draft") is not False or data.get("prerelease") is not False:
        return ReleaseCheck("unavailable")
    if candidate <= current:
        return ReleaseCheck("up_to_date")
    assets = data.get("assets")
    if not isinstance(assets, list):
        return ReleaseCheck("unavailable")
    installer_name = f"AIWindows-Client-Setup-{tag[1:]}.exe"
    installers = [a for a in assets if isinstance(a, dict) and a.get("name") == installer_name]
    if len(installers) != 1:
        return ReleaseCheck("unavailable")
    installer = installers[0]
    digest = installer.get("digest")
    size = installer.get("size")
    if (
        installer.get("state") != "uploaded"
        or type(size) is not int
        or size <= 0
        or not isinstance(digest, str)
        or _DIGEST.fullmatch(digest) is None
    ):
        return ReleaseCheck("unavailable")
    # Open only our canonical human-facing release page, not an API-supplied
    # asset URL. This check is not an Authenticode verification or installer.
    return ReleaseCheck("available", tag[1:], _RELEASE_PAGE + tag)


def check_stable_release(current_version: str, *, transport=None) -> ReleaseCheck:
    """Check only the public release endpoint; never share session credentials."""
    deadline = time.monotonic() + 10
    try:
        with httpx.Client(
            timeout=5.0,
            follow_redirects=False,
            transport=transport,
        ) as client, client.stream(
            "GET",
            _RELEASE_API,
            headers={"Accept": "application/vnd.github+json"},
        ) as response:
            if response.status_code == 404:
                return ReleaseCheck("no_stable")
            if response.status_code != 200:
                return ReleaseCheck("unavailable")
            body = bytearray()
            for chunk in response.iter_bytes():
                if len(body) + len(chunk) > _MAX_METADATA or time.monotonic() > deadline:
                    return ReleaseCheck("unavailable")
                body.extend(chunk)
        return select_release(json.loads(body), current_version)
    except (httpx.HTTPError, ValueError):
        return ReleaseCheck("unavailable")
