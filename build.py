import csv
import html
from collections import Counter
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "codes.csv"
TEMPLATE_PATH = ROOT / "template.html"
INDEX_TEMPLATE_PATH = ROOT / "index-template.html"
AMAZON_TAG = "technolo05150-20"  # Optional: set e.g. "yourtag-20" for rows using amazon_query

# Preferred display order on index.html; any other brands appear alphabetically after these
BRAND_ORDER = ["Bosch", "Samsung", "LG", "Whirlpool", "GE"]


def resolve_amazon_url(row: dict) -> str:
    direct_url = (row.get("amazon_url") or "").strip()
    if direct_url:
        return direct_url
    query = (row.get("amazon_query") or "").strip()
    if not query:
        return "#"
    url = f"https://www.amazon.com/s?k={quote_plus(query)}"
    if AMAZON_TAG:
        url += f"&tag={quote_plus(AMAZON_TAG)}"
    return url


def brand_sort_key(brand: str) -> tuple:
    clean = brand.strip()
    lower = clean.lower()
    order_lookup = {b.lower(): idx for idx, b in enumerate(BRAND_ORDER)}
    if lower in order_lookup:
        return (0, order_lookup[lower], "")
    return (1, 0, lower)


def main() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    index_template = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")

    rows = []
    with CSV_PATH.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("slug") or "").strip():
                rows.append(row)

    # Sort rows by brand (preserving CSV order within each brand)
    rows.sort(key=lambda r: brand_sort_key(r.get("brand") or ""))

    cards = []
    brand_counts = Counter()
    count = 0

    for row in rows:
        slug = (row.get("slug") or "").strip()
        brand = (row.get("brand") or "").strip()
        appliance = (row.get("appliance") or "").strip()
        code = (row.get("code") or "").strip()
        title = (row.get("title") or "").strip()
        meaning = (row.get("meaning") or "").strip()
        step1 = (row.get("step1") or "").strip()
        step2 = (row.get("step2") or "").strip()
        step3 = (row.get("step3") or "").strip()
        part_name = (row.get("part_name") or "").strip()
        tools = (row.get("tools") or "").strip()
        fitment_tip = (row.get("fitment_tip") or "").strip()
        amazon_url = resolve_amazon_url(row)

        out_name = f"error-{slug}.html"
        rendered = (
            template.replace("{{BRAND}}", html.escape(brand))
            .replace("{{APPLIANCE}}", html.escape(appliance))
            .replace("{{APPLIANCE_LOWER}}", html.escape(appliance.lower()))
            .replace("{{CODE}}", html.escape(code))
            .replace("{{TITLE}}", html.escape(title))
            .replace("{{MEANING}}", html.escape(meaning))
            .replace("{{STEP1}}", html.escape(step1))
            .replace("{{STEP2}}", html.escape(step2))
            .replace("{{STEP3}}", html.escape(step3))
            .replace("{{PART_NAME}}", html.escape(part_name))
            .replace("{{TOOLS}}", html.escape(tools))
            .replace("{{FITMENT_TIP}}", html.escape(fitment_tip))
            .replace("{{AMAZON_URL}}", html.escape(amazon_url, quote=True))
        )

        (ROOT / out_name).write_text(rendered, encoding="utf-8")

        brand_key = brand.lower()
        brand_counts[brand] += 1
        search_blob = f"{brand} {appliance} {code} {title} {part_name}".lower()

        card = (
            f'      <li class="code-item" data-brand="{html.escape(brand_key, quote=True)}" '
            f'data-search="{html.escape(search_blob, quote=True)}">\n'
            f'        <a class="code-link" href="{html.escape(out_name, quote=True)}">\n'
            f'          <span class="code-name">{html.escape(brand)} {html.escape(code)}</span>\n'
            f'          <span class="code-desc">{html.escape(appliance)} &mdash; {html.escape(title)}</span>\n'
            "        </a>\n"
            "      </li>"
        )
        cards.append(card)
        count += 1

    pills = []
    for brand_name, brand_total in brand_counts.items():
        pills.append(
            f'        <button type="button" class="pill" data-brand="{html.escape(brand_name.lower(), quote=True)}">'
            f"{html.escape(brand_name)} ({brand_total})</button>"
        )

    index_html = (
        index_template.replace("{{TOTAL_COUNT}}", str(count))
        .replace("{{BRAND_PILLS}}", "\n".join(pills))
        .replace("{{CARDS}}", "\n".join(cards))
    )
    (ROOT / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Generated {count} error pages and updated index.html.")


if __name__ == "__main__":
    main()