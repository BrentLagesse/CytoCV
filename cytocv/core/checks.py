"""CytoCV checks for manage.py check --deploy. Never print setting values."""

from django.conf import settings
from django.core.checks import Tags, Warning, register

from accounts.security.recaptcha import recaptcha_enabled


@register(Tags.security, deploy=True)
def production_controls(app_configs, **kwargs):
    issues = []
    if not settings.SECURITY_STRICT:
        issues.append(Warning(
            "Enable CytoCV strict security for production.",
            hint="Use CYTOCV_DEBUG=0 and remove any strict-mode override.",
            id="cytocv.W001",
        ))

    limits = settings.SECURITY_RATE_LIMIT
    if (
        not settings.SECURITY_RATE_LIMIT_ENABLED
        or limits["max_attempts"] <= 0
        or limits["window_seconds"] <= 0
        or limits["mode"] not in {"sliding", "lockout"}
    ):
        issues.append(Warning(
            "Login throttling is disabled or its settings are invalid.",
            hint="Enable CYTOCV_RATE_LIMIT_ENABLED and check the mode, limit and window.",
            id="cytocv.W002",
        ))

    if settings.RECAPTCHA_ENABLED and (
        not recaptcha_enabled() or not settings.RECAPTCHA_EXPECTED_HOSTNAMES
    ):
        issues.append(Warning(
            "reCAPTCHA is enabled without both keys and a hostname list.",
            hint="Check the deployment's reCAPTCHA credentials and expected hostnames.",
            id="cytocv.W003",
        ))

    if settings.SEGMENT_SAVE_DEBUG_ARTIFACTS:
        issues.append(Warning(
            "Segmentation debug output is enabled.",
            hint="Set CYTOCV_SEGMENT_SAVE_DEBUG_ARTIFACTS=0 after diagnostics.",
            id="cytocv.W004",
        ))
    if (
        "core.middleware.security_headers.ContentSecurityPolicyMiddleware" not in settings.MIDDLEWARE
        or {"'unsafe-inline'", "'unsafe-eval'", "*"}.intersection(
            (*settings.CSP_SCRIPT_SRC, *settings.CSP_STYLE_SRC)
        )
    ):
        issues.append(Warning(
            "CytoCV's browser policy is absent or permits broad script or style execution.",
            hint="Enable CSP middleware and use explicit script and style sources.",
            id="cytocv.W005",
        ))
    return issues
