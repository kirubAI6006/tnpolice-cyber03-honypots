"""Adaptive e-commerce website interaction agent (S7).
- Enforces domain allowlist + SSRF private-IP guard (except explicit local authorised test sites).
- Detects chat widgets, enquiry forms, and seller contacts dynamically via semantic DOM/ARIA cues
  (zero hardcoded site-specific CSS selectors).
- Hard-stops immediately on CAPTCHA, login wall, or payment checkout.
"""
import hashlib
import ipaddress
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urlparse
import httpx

from app.intelligence.extraction import extract_from_text

DEFAULT_ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

_HARD_STOP_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("CAPTCHA", re.compile(r"\b(captcha|recaptcha|hcaptcha|verify you are human|turnstile)\b", re.I)),
    ("LOGIN_WALL", re.compile(r"\b(sign in to continue|login required|enter password to view)\b", re.I)),
    ("PAYMENT_CHECKOUT", re.compile(r"\b(enter card number|cvv|proceed to pay|complete payment|upi pin)\b", re.I)),
]


class _SemanticDOMParser(HTMLParser):
    """Extracts accessible roles, forms, inputs, buttons, and visible text without site-specific selectors."""
    def __init__(self) -> None:
        super().__init__()
        self.text_chunks: list[str] = []
        self.forms: list[dict] = []
        self.buttons: list[dict] = []
        self.chat_widgets: list[dict] = []
        self._in_script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in ("script", "style"):
            self._in_script = True
            return
        role = a.get("role", "").lower()
        aria = a.get("aria-label", "")
        combined = f"{role} {aria} {a.get('title', '')} {a.get('placeholder', '')} {a.get('name', '')}".lower()

        if tag == "form":
            self.forms.append({"action": a.get("action", ""), "aria_label": aria, "purpose": combined.strip()})
        if tag == "button" or role == "button":
            self.buttons.append({"aria_label": aria, "role": role})
        if any(k in combined for k in ("chat", "support", "message seller", "live help")):
            self.chat_widgets.append({"tag": tag, "aria_label": aria, "role": role})

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if not self._in_script and data.strip():
            self.text_chunks.append(data.strip())


@dataclass
class SiteInspectionResult:
    url: str
    status: str  # INTERACTED | HARD_STOP | UNSUPPORTED | BLOCKED
    stop_reason: str = ""
    detected_interface: str = ""  # LIVE_CHAT_WIDGET | ENQUIRY_FORM | NONE
    dom_sha256: str = ""
    extracted_indicators: list[dict] = field(default_factory=list)
    notes: str = ""


def validate_target_url(url: str, allowed_hosts: set[str] | None = None) -> tuple[bool, str]:
    allowed = allowed_hosts or DEFAULT_ALLOWED_HOSTS
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False, "Only http/https URLs permitted"
    host = (parsed.hostname or "").lower()
    if not host:
        return False, "Missing hostname"
    if host not in allowed:
        # Block SSRF to private/link-local/metadata IPs
        try:
            ip = ipaddress.ip_address(host)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                return False, f"SSRF blocked: private/internal IP {host} not in allowlist"
        except ValueError:
            pass
        return False, f"Domain '{host}' is not in approved e-commerce allowlist"
    return True, "ok"


def inspect_html_adaptively(url: str, html: str) -> SiteInspectionResult:
    dom_hash = hashlib.sha256(html.encode("utf-8")).hexdigest()
    parser = _SemanticDOMParser()
    parser.feed(html)
    visible_text = " ".join(parser.text_chunks)

    # Hard-stop checks first
    for reason, pat in _HARD_STOP_PATTERNS:
        if pat.search(visible_text):
            return SiteInspectionResult(
                url=url,
                status="HARD_STOP",
                stop_reason=reason,
                detected_interface="NONE",
                dom_sha256=dom_hash,
                notes=f"Agent halted immediately due to {reason}",
            )

    # Adaptive interface discovery (no hardcoded site CSS IDs)
    interface = "NONE"
    if parser.chat_widgets:
        interface = "LIVE_CHAT_WIDGET"
    elif parser.forms:
        interface = "ENQUIRY_FORM"

    indicators = [
        {
            "type": item.indicator_type,
            "raw_value": item.raw_value,
            "norm_value": item.norm_value,
            "classification": item.classification,
        }
        for item in extract_from_text(visible_text)
    ]

    if interface == "NONE":
        return SiteInspectionResult(
            url=url,
            status="UNSUPPORTED",
            stop_reason="NO_PERMITTED_CONTACT_INTERFACE",
            detected_interface="NONE",
            dom_sha256=dom_hash,
            extracted_indicators=indicators,
            notes="No live chat widget or seller enquiry form detected; halted cleanly.",
        )

    return SiteInspectionResult(
        url=url,
        status="INTERACTED",
        detected_interface=interface,
        dom_sha256=dom_hash,
        extracted_indicators=indicators,
        notes=f"Adaptively detected {interface}; extracted {len(indicators)} seller indicator(s).",
    )


def run_ecommerce_inspection(url: str, allowed_hosts: set[str] | None = None) -> SiteInspectionResult:
    ok, reason = validate_target_url(url, allowed_hosts)
    if not ok:
        return SiteInspectionResult(url=url, status="BLOCKED", stop_reason=reason, notes=reason)
    try:
        r = httpx.get(url, timeout=6.0, follow_redirects=False)
        if r.status_code != 200:
            return SiteInspectionResult(
                url=url, status="UNSUPPORTED", stop_reason=f"HTTP_{r.status_code}", notes=f"Unexpected HTTP {r.status_code}"
            )
        return inspect_html_adaptively(url, r.text)
    except Exception as exc:
        return SiteInspectionResult(url=url, status="UNSUPPORTED", stop_reason="FETCH_ERROR", notes=str(exc))
