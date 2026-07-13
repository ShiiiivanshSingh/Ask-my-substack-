import csv
import os
import re
import glob


def _read_rows(path):
    if path is None:
        return []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def _strip_html(text):
    """Remove HTML tags and collapse whitespace."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"&#\d+;", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _read_html_body(html_path):
    """Extract readable text from an article HTML file."""
    try:
        with open(html_path, encoding="utf-8") as f:
            html = f.read()
        # Try to grab <body> contents first
        body_match = re.search(r"<body[^>]*>(.*?)</body>", html, re.DOTALL | re.IGNORECASE)
        content = body_match.group(1) if body_match else html
        return _strip_html(content)
    except FileNotFoundError:
        return ""


def load_substack_kb(posts_csv_path, posts_dir=None):
    """Build one text chunk per published Substack article.

    Reads metadata from posts.csv and article body from the individual
    HTML files in posts_dir (defaults to <csv_dir>/posts/).

    Args:
        posts_csv_path: path to posts.csv from Substack export
        posts_dir:      directory containing per-article HTML files
                        (auto-detected if None)

    Returns:
        list of plain-text chunk strings, one per published article
    """
    rows = _read_rows(posts_csv_path)
    if not rows:
        return []

    if posts_dir is None:
        posts_dir = os.path.join(os.path.dirname(posts_csv_path), "posts")

    chunks = []
    for row in rows:
        # Only index published posts
        if row.get("is_published", "").lower() != "true":
            continue

        post_id = row.get("post_id", "").strip()
        title = row.get("title", "").strip() or "(Untitled)"
        subtitle = row.get("subtitle", "").strip()
        date = row.get("post_date", "").strip()
        # Trim to just the date part (ISO timestamps have time too)
        if "T" in date:
            date = date.split("T")[0]

        # Find the HTML file for this post_id.
        # The post_id field in the CSV is already the filename stem
        # (e.g. "203369114.rosetta-1999") so just append .html.
        body = ""
        if post_id and os.path.isdir(posts_dir):
            direct = os.path.join(posts_dir, f"{post_id}.html")
            if os.path.exists(direct):
                body = _read_html_body(direct)
            else:
                # Fallback: glob in case the naming differs slightly
                pattern = os.path.join(posts_dir, f"{post_id}*.html")
                matches = glob.glob(pattern)
                if matches:
                    body = _read_html_body(matches[0])

        lines = [f"Article: {title}"]
        if subtitle:
            lines.append(f"Subtitle: {subtitle}")
        if date:
            lines.append(f"Published: {date}")
        
        slug = post_id.split(".")[-1] if "." in post_id else post_id
        if slug:
            lines.append(f"URL: https://sh1vansh.substack.com/p/{slug}")

        if body:
            lines.append(f"Content: {body}")

        chunks.append("\n".join(lines))

    return chunks


def load_author_chunk(profile_path):
    """Optional: load author bio/profile from a single-row CSV.

    Accepted columns: Name, Bio, Substack_URL, Location, Tagline
    """
    rows = _read_rows(profile_path)
    if not rows:
        return None
    p = rows[0]
    lines = ["Author profile"]
    for key in ("Name", "Bio", "Substack_URL", "Location", "Tagline"):
        for k in p:
            if k.strip().lower() == key.lower() and p[k].strip():
                lines.append(f"{key}: {p[k].strip()}")
                break
    return "\n".join(lines) if len(lines) > 1 else None
