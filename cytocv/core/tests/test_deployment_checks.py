"""Production warnings run on demand and do not expose credentials."""

from django.core.checks import Tags, run_checks
from django.test import SimpleTestCase, override_settings

from core.checks import production_controls


@override_settings(
    SECURITY_STRICT=True,
    SECURITY_RATE_LIMIT_ENABLED=True,
    SECURITY_RATE_LIMIT={"mode": "sliding", "max_attempts": 15, "window_seconds": 60},
    SEGMENT_SAVE_DEBUG_ARTIFACTS=False,
    RECAPTCHA_ENABLED=False,
)
class DeploymentCheckTests(SimpleTestCase):
    def test_defaults_with_optional_captcha_disabled(self):
        self.assertEqual(production_controls(None), [])

    @override_settings(SECURITY_STRICT=False, SEGMENT_SAVE_DEBUG_ARTIFACTS=True)
    def test_warnings_are_deploy_only(self):
        def issues(deploy):
            return {
                issue.id
                for issue in run_checks(tags=[Tags.security], include_deployment_checks=deploy)
                if issue.id.startswith("cytocv.")
            }

        self.assertEqual(issues(False), set())
        self.assertEqual(issues(True), {"cytocv.W001", "cytocv.W004"})

    def test_deploy_warns_when_browser_protection_is_missing_or_weakened(self):
        for change in (
            {"MIDDLEWARE": []},
            {"CSP_SCRIPT_SRC": ("'self'", "'unsafe-inline'")},
            {"CSP_SCRIPT_SRC": ("'unsafe-eval'",)},
            {"CSP_STYLE_SRC": ("'self'", "'unsafe-inline'")},
            {"CSP_STYLE_SRC": ("*",)},
        ):
            with self.subTest(change=change), self.settings(**change):
                self.assertEqual([w.id for w in production_controls(None)], ["cytocv.W005"])

    def test_login_limits(self):
        for override in (
            {"SECURITY_RATE_LIMIT_ENABLED": False},
            {"SECURITY_RATE_LIMIT": {"max_attempts": 0, "window_seconds": 60, "mode": "sliding"}},
            {"SECURITY_RATE_LIMIT": {"max_attempts": 5, "window_seconds": -1, "mode": "lockout"}},
            {"SECURITY_RATE_LIMIT": {"max_attempts": 5, "window_seconds": 60, "mode": "typo"}},
        ):
            with self.subTest(override=override), self.settings(**override):
                self.assertEqual([w.id for w in production_controls(None)], ["cytocv.W002"])

    @override_settings(
        RECAPTCHA_ENABLED=True,
        RECAPTCHA_SITE_KEY="dummy-site",
        RECAPTCHA_SECRET_KEY="dummy-private",
        RECAPTCHA_EXPECTED_HOSTNAMES=("example.org",),
    )
    def test_captcha_requires_both_keys_and_hosts(self):
        self.assertEqual(production_controls(None), [])
        for absent in ("RECAPTCHA_SITE_KEY", "RECAPTCHA_SECRET_KEY", "RECAPTCHA_EXPECTED_HOSTNAMES"):
            with self.subTest(absent=absent), self.settings(**{absent: ""}):
                warnings = production_controls(None)
                self.assertEqual([w.id for w in warnings], ["cytocv.W003"])
                self.assertNotIn("dummy-private", str(warnings[0]))
                self.assertNotIn("dummy-site", str(warnings[0]))
