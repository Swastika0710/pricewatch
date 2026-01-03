# scrape.py
import json
import re
import time
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

_PRICE_RE = re.compile(r"(\d+(?:[.,]\d+)?)")

@dataclass
class ScrapeSpec:
    url: str
    user_agent: str
    request_delay_s: float = 3.0
    timeout_s: int = 30

def robots_allows(url: str, user_agent: str) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
    except Exception:
        return False
    return rp.can_fetch(user_agent, url)

def fetch_html(spec: ScrapeSpec) -> str:
    time.sleep(spec.request_delay_s)
    headers = {"User-Agent": spec.user_agent, "Accept-Language": "en-GB,en;q=0.9"}
    r = requests.get(spec.url, headers=headers, timeout=spec.timeout_s)
    r.raise_for_status()
    return r.text

def parse_price_css(html: str, css_selector: str) -> float:
    soup = BeautifulSoup(html, "lxml")
    el = soup.select_one(css_selector)
    if el is None:
        raise ValueError(f"CSS selector not found: {css_selector}")
    text = el.get_text(" ", strip=True).replace(",", "")
    m = _PRICE_RE.search(text)
    if not m:
        raise ValueError(f"Could not parse price from: {text}")
    return float(m.group(1))

def _first_jsonld_obj(soup: BeautifulSoup) -> list[dict]:
    out = []
    for tag in soup.select('script[type="application/ld+json"]'):
        raw = (tag.string or "").strip()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict):
                out.append(obj)
            elif isinstance(obj, list):
                out.extend([x for x in obj if isinstance(x, dict)])
        except Exception:
            continue
    return out

def parse_price_jsonld(html: str) -> float:
    soup = BeautifulSoup(html, "lxml")
    objs = _first_jsonld_obj(soup)
    for obj in objs:
        # Common patterns: {"offers": {"price": "12.34"}} or offers list
        offers = obj.get("offers")
        if isinstance(offers, dict) and "price" in offers:
            return float(str(offers["price"]).replace(",", ""))
        if isinstance(offers, list):
            for off in offers:
                if isinstance(off, dict) and "price" in off:
                    return float(str(off["price"]).replace(",", ""))
    raise ValueError("Could not find JSON-LD offers.price")

def scrape_price(*, spec: ScrapeSpec, price_css: Optional[str], price_jsonld: bool) -> float:
    if not robots_allows(spec.url, spec.user_agent):
        raise PermissionError(f"Blocked by robots.txt: {spec.url}")
    html = fetch_html(spec)
    if price_jsonld:
        return parse_price_jsonld(html)
    if price_css:
        return parse_price_css(html, price_css)
    raise ValueError("No parsing method provided (price_css or price_jsonld)")
