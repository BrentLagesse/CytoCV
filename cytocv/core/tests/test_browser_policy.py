"""Regression coverage for browser security headers and CAPTCHA pages."""

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings

from core.middleware.security_headers import ContentSecurityPolicyMiddleware


class PolicyMiddlewareTests(SimpleTestCase):
    def test_report_only_does_not_replace_enforcement(self):
        policy = "default-src 'none'"
        for name in ("Content-Security-Policy", "Content-Security-Policy-Report-Only"):
            with self.subTest(header=name):
                response = HttpResponse(headers={name: policy})
                middleware = ContentSecurityPolicyMiddleware(lambda request: response)
                result = middleware(RequestFactory().get("/"))
                self.assertEqual(result[name], policy)
                if name.endswith("-Report-Only"):
                    self.assertEqual(result["Content-Security-Policy"], middleware.policy)


class BrowserPolicyTests(TestCase):
    def test_enforced_policy_on_public_pages_and_redirects(self):
        for url in ("/", "/signin/", "/signup/", "/admin/login/", "/dashboard/"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertIn(response.status_code, (200, 302))
                policy = response["Content-Security-Policy"]
                rules = {}
                for entry in policy.split(";"):
                    key, *sources = entry.split()
                    rules[key] = set(sources)
                for directive in ("script-src-attr", "style-src-attr", "object-src", "frame-ancestors"):
                    self.assertEqual(rules[directive], {"'none'"})
                for directive in ("script-src", "style-src"):
                    self.assertIn("'self'", rules[directive])
                    self.assertFalse({"'unsafe-inline'", "'unsafe-eval'", "*"} & rules[directive])
                self.assertNotIn("cdn.jsdelivr.net", policy)
                self.assertIn("https://fonts.googleapis.com", rules["style-src"])
                self.assertTrue({"data:", "blob:"} <= rules["img-src"])

    @override_settings(RECAPTCHA_ENABLED=True, RECAPTCHA_SITE_KEY="example", RECAPTCHA_SECRET_KEY="fixture")
    def test_captcha_resources_and_loader_on_both_gates(self):
        for path in ("/signin/", "/signup/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, 'class="g-recaptcha"')
                self.assertContains(response, "https://www.google.com/recaptcha/api.js", count=1)
                self.assertIn("https://www.gstatic.com/recaptcha/", response["Content-Security-Policy"])
                self.assertIn("https://www.google.com/recaptcha/", response["Content-Security-Policy"])

    @override_settings(RECAPTCHA_ENABLED=False)
    def test_pages_without_captcha_do_not_load_the_provider(self):
        for path in ("/signin/", "/signup/"):
            with self.subTest(path=path):
                self.assertNotContains(self.client.get(path), "https://www.google.com/recaptcha/api.js")
