"""Offline tests for the Windows GitHub release check."""

import unittest

import httpx

from aiwindows_client.core.github_release_check import check_stable_release, select_release


def make_release(tag="v1.0.3"):
    return {
        "tag_name": tag,
        "prerelease": False,
        "draft": False,
        "html_url": "https://example.invalid/do-not-open",
        "assets": [{
            "name": f"AIWindows-Client-Setup-{tag[1:]}.exe",
            "state": "uploaded",
            "size": 123,
            "digest": "sha256:" + "a" * 64,
            "browser_download_url": "https://example.invalid/do-not-download",
        }],
    }


class GithubWindowsReleaseTest(unittest.TestCase):
    def test_only_canonical_tag_link(self):
        value = select_release(make_release(), "1.0.2")
        self.assertEqual(value.status, "available")
        self.assertEqual(value.version, "1.0.3")
        self.assertEqual(value.url, "https://github.com/derleiti/aiwindows-client/releases/tag/v1.0.3")

    def test_numeric_version_order_and_no_downgrades(self):
        self.assertEqual(select_release(make_release("v1.0.10"), "1.0.9").status, "available")
        for version in ("1.0.3", "1.1.0"):
            self.assertEqual(select_release(make_release(), version).status, "up_to_date")

    def test_draft_prerelease_and_missing_flags(self):
        for key in ("draft", "prerelease"):
            for value in (True, None, "false"):
                with self.subTest(key=key, value=value):
                    self.assertEqual(select_release(make_release() | {key: value}, "1.0.2").status, "unavailable")

    def test_bad_release_tags_and_installed_versions(self):
        for tag in ("v1.0.3-rc1", "v01.0.3", "v1.0.3/evil", "v1.0.3\n", 4):
            self.assertEqual(select_release(make_release() | {"tag_name": tag}, "1.0.2").status, "unavailable")
        self.assertEqual(select_release(make_release(), "source").status, "unavailable")

    def test_installer_type_state_digest_and_size(self):
        mutations = (
            {"name": "AIWindows-Client-1.0.3.exe"},
            {"name": "AIWindows-Client-Setup-1.0.3-arm64.exe"},
            {"state": "new"},
            {"digest": None},
            {"digest": "sha256:xyz"},
            {"size": True},
            {"size": 0},
        )
        for mutation in mutations:
            data = make_release()
            data["assets"][0].update(mutation)
            with self.subTest(mutation=mutation):
                self.assertEqual(select_release(data, "1.0.2").status, "unavailable")

    def test_duplicate_matches_fail_closed(self):
        data = make_release()
        data["assets"] *= 2
        self.assertEqual(select_release(data, "1.0.2").status, "unavailable")

    def test_transport_uses_public_api_once_without_authorization_or_redirect(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(302, headers={"Location": "https://example.invalid/"})

        result = check_stable_release("1.0.1", transport=httpx.MockTransport(handler))
        self.assertEqual(result.status, "unavailable")
        self.assertEqual([str(r.url) for r in calls], [
            "https://api.github.com/repos/derleiti/aiwindows-client/releases/latest"
        ])
        self.assertNotIn("Authorization", calls[0].headers)

    def test_http_success_and_absent_stable_or_rate_limit(self):
        for status, expected in ((200, "available"), (404, "no_stable"), (429, "unavailable")):
            transport = httpx.MockTransport(lambda _r: httpx.Response(status, json=make_release()))
            self.assertEqual(check_stable_release("1.0.1", transport=transport).status, expected)

    def test_malformed_and_oversized_metadata(self):
        for payload in (b"not-json", b"x" * (256 * 1024 + 1)):
            transport = httpx.MockTransport(lambda _r: httpx.Response(200, content=payload))
            self.assertEqual(check_stable_release("1.0.1", transport=transport).status, "unavailable")

    def test_offline(self):
        def offline(request):
            raise httpx.ConnectError("offline", request=request)

        self.assertEqual(check_stable_release("1.0.1", transport=httpx.MockTransport(offline)).status, "unavailable")
