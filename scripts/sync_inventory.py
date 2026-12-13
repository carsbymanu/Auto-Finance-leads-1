#!/usr/bin/env python3
"""Mirror vehicle inventory from cardealsdirect.ca into inventory.json."""
import json, re, sys, time, datetime, pathlib
import requests
from bs4 import BeautifulSoup

BASE = "https://www.cardealsdirect.ca"
LIST_URL = BASE + "/used-cars/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "public" / "inventory.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; iamapproved-inventory-sync/1.0)"}
MAX_PAGES = 30
VIN_RE = re.compile(r"\b[A-HJ-NPR-Z0-9]{17}\b")
DETAIL_RE = re.compile(r"/cars/used/(\d{4})-([^/]+)-(\d+)/?$")


def get(url):
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.text


def money(label, text):
    m = re.search(label + r"[^$]{0,40}\$\s*([\d,]+)", text, re.I)
    return int(m.group(1).replace(",", "")) if m else None


def parse_cards(html):
    soup = BeautifulSoup(html, "html.parser")
    cars = {}
    for a in soup.find_all("a", href=DETAIL_RE):
        href = a["href"]
        url = href if href.startswith("http") else BASE + href
        m = DETAIL_RE.search(href)
        vid = m.group(3)
        if vid in cars:
            continue
        # climb to the smallest ancestor holding exactly one VIN
        card = a
        for _ in range(10):
            card = card.parent
            if card is None:
                break
            text = card.get_text(" ", strip=True)
            vins = set(VIN_RE.findall(text))
            if len(vins) == 1:
                break
        else:
            card = None
        if card is None:
            continue
        text = card.get_text(" ", strip=True)
        heading = card.find(["h1", "h2", "h3", "h4"])
        title = heading.get_text(" ", strip=True) if heading else m.group(1) + " " + m.group(2).replace("-", " ")
        km = re.search(r"([\d,]+)\s*km", text, re.I)
        stock = re.search(r"Stock\s*(?:#|number|no\.?)?\s*:?\s*([A-Za-z0-9-]+)", text, re.I)
        cars[vid] = {
            "id": vid,
            "year": int(m.group(1)),
            "title": title,
            "slug": m.group(2).replace("-", " "),
            "finance_price": money("Finance", text),
            "cash_price": money("Cash", text),
            "km": int(km.group(1).replace(",", "")) if km else None,
            "stock": stock.group(1) if stock else None,
            "vin": VIN_RE.search(text).group(0),
            "certified": "certified pre-owned" in text.lower(),
            "url": url,
            "image": None,
        }
    return cars


def fetch_image(url):
    try:
        soup = BeautifulSoup(get(url), "html.parser")
        og = soup.find("meta", property="og:image")
        if og and og.get("content"):
            return og["content"]
        img = soup.find("img", src=re.compile(r"(vehicle|inventory|photo|cdn)", re.I))
        return img["src"] if img else None
    except Exception as e:
        print("image fetch failed", url, e, file=sys.stderr)
        return None


def main():
    old = {}
    if OUT.exists():
        old = {v["id"]: v for v in json.loads(OUT.read_text()).get("vehicles", [])}

    found = {}
    for page in range(1, MAX_PAGES + 1):
        url = LIST_URL if page == 1 else f"{LIST_URL}?cpage={page}"
        new = {k: v for k, v in parse_cards(get(url)).items() if k not in found}
        print(f"page {page}: {len(new)} new vehicles")
        if not new:
            break
        found.update(new)
        time.sleep(1)

    # Safety: never wipe the site if the scrape looks broken
    if len(found) < 5 or (old and len(found) < len(old) * 0.5):
        print(f"Only {len(found)} vehicles found (had {len(old)}). Aborting, keeping old data.")
        sys.exit(1)

    for vid, car in found.items():
        if vid in old and old[vid].get("image"):
            car["image"] = old[vid]["image"]
        else:
            car["image"] = fetch_image(car["url"])
            time.sleep(0.5)

    vehicles = sorted(found.values(), key=lambda v: (-v["year"], v["title"]))
    data = {"updated": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "count": len(vehicles), "vehicles": vehicles}
    # keep file stable when nothing changed so no empty commits
    if OUT.exists() and json.loads(OUT.read_text()).get("vehicles") == vehicles:
        print("No changes.")
        return
    OUT.write_text(json.dumps(data, indent=1))
    print(f"Wrote {len(vehicles)} vehicles.")


if __name__ == "__main__":
    main()
