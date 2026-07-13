"""
Parses a Substack "export your data" takeout (the zip you download from
Substack's settings) into plain-text chunks that match the same shape
your other loaders (load_letterboxd_kb, load_profile_chunk, etc.) use.

Expected folder layout after unzipping:
    substack_takeout/
        posts.csv
        email_list.<username>.csv
        posts/
            <post_id>.<slug>.html
            <post_id>.<slug>.delivers.csv
            <post_id>.<slug>.opens.csv
"""

import csv
from pathlib import Path
from bs4 import BeautifulSoup


def _clean_html_to_text(html: str) -> str:
    """Strip Substack's rich HTML (images, embeds, links) down to plain
    readable text, similar to how your diary/review text is plain text."""
    soup = BeautifulSoup(html, "html.parser")

    # Substack embeds captions/alt text for images/links that aren't
    # useful as prose -- drop those tags entirely rather than including
    # their text.
    for tag in soup.find_all(["figure", "img", "iframe", "script", "style"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    # Collapse excess blank lines left behind after stripping tags.
    lines = [line.strip() for line in text.split("\n")]
    lines = [line for line in lines if line]
    return "\n\n".join(lines)


def load_substack_posts(takeout_dir: str, skip_drafts: bool = True):
    """
    Returns a list of chunk dicts:
        {
            "title": str,
            "subtitle": str,
            "date": str,        # ISO date, "" if unpublished/draft
            "text": str,        # cleaned post body
        }

    Only posts that have a matching .html file are included (Substack's
    posts.csv sometimes lists draft rows with no corresponding file).
    """
    takeout_path = Path(takeout_dir)
    posts_csv = takeout_path / "posts.csv"
    posts_dir = takeout_path / "posts"

    chunks = []

    with open(posts_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if skip_drafts and row.get("is_published", "").lower() != "true":
                continue

            post_id = row["post_id"]
            html_path = posts_dir / f"{post_id}.html"
            if not html_path.exists():
                continue

            with open(html_path, encoding="utf-8") as hf:
                raw_html = hf.read()

            body_text = _clean_html_to_text(raw_html)
            if not body_text:
                continue

            chunks.append({
                "title": row.get("title", "").strip(),
                "subtitle": row.get("subtitle", "").strip(),
                "date": row.get("post_date", "").strip(),
                "text": body_text,
            })

    return chunks


def format_substack_chunk(entry: dict) -> str:
    """Flattens one parsed post into a single text blob, in case your
    KB builder expects one big string per source (like your
    profile/comments loaders do) rather than a list of dicts."""
    header_bits = [entry["title"]]
    if entry["subtitle"]:
        header_bits.append(entry["subtitle"])
    if entry["date"]:
        header_bits.append(f"({entry['date'][:10]})")
    header = " — ".join(header_bits)
    return f"{header}\n\n{entry['text']}"


if __name__ == "__main__":
    # Quick manual test against the unzipped takeout folder
    posts = load_substack_posts("substack_takeout")
    print(f"loaded {len(posts)} published posts\n")
    for p in posts[:3]:
        print("=" * 60)
        print(format_substack_chunk(p)[:500])
        print()
