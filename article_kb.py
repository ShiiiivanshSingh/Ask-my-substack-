import re
from pipeline import LocalKB, HashingEmbedder, chunk_text


class ArticleEmbedder(HashingEmbedder):
    """HashingEmbedder with stopwords tuned for written essays
    (removes the movie-specific terms from the parent class)."""

    STOPWORDS = {
        "a", "an", "the", "is", "are", "was", "were", "what", "how",
        "when", "where", "who", "which", "of", "to", "in", "on",
        "for", "and", "or", "our", "it", "its", "be", "do", "does",
        "i", "my", "did", "have", "has", "having",
        "about", "that", "this", "with", "from", "by", "at",
        "tell", "wrote", "write", "written", "article", "essay",
        "post", "piece", "substack", "just", "so", "very",
    }


def _make_title_header(article_chunk):
    """Build a short, keyword-dense chunk for title-based queries.

    Returns a string like:
        Article: a guide to gaslight your way into a false sense of security
        gaslight guide security manipulation false sense
        a guide to gaslight your way into a false sense of security
    (Title repeated / key words extracted so cosine similarity is high for
    short title queries like "gaslight guide article".)
    """
    first_line = article_chunk.split("\n")[0]  # "Article: <title>"
    title = first_line.replace("Article:", "").strip()

    # Grab published date + subtitle from top metadata lines
    meta_lines = []
    for line in article_chunk.split("\n")[1:4]:
        if line.startswith("Published:") or line.startswith("Subtitle:"):
            meta_lines.append(line)

    # Extract non-stopword keywords from title for extra weight
    stopwords = ArticleEmbedder.STOPWORDS
    keywords = [w for w in re.findall(r"[a-z0-9]+", title.lower()) if w not in stopwords]

    parts = [first_line] + meta_lines
    if keywords:
        parts.append(" ".join(keywords))
    # Repeat the title text so it has higher TF weight
    parts.append(title)

    return "\n".join(parts)


def build_article_kb(chunks, extra_entries=None, store_dir="store_shelf"):
    """Build and persist a LocalKB from article chunks.

    Strategy:
    1. For every article, add a SHORT title-header chunk (very high similarity
       to short title-based queries like "gaslight guide article").
    2. Split the full article into overlapping 300-word sub-chunks, each
       prefixed with the title line so passage-level queries still hit.

    Args:
        chunks:        list of article text strings from article_loader
        extra_entries: dict of {label: text} for bonus context (e.g. author bio)
        store_dir:     directory where kb.npy / kb.json are saved

    Returns:
        A loaded LocalKB instance ready to query.
    """
    import os
    os.makedirs(store_dir, exist_ok=True)

    embedder = ArticleEmbedder()
    kb = LocalKB(embedder, confidence_threshold=0.05, path=f"{store_dir}/kb")

    all_sub_chunks = []

    for article_chunk in chunks:
        title_line = article_chunk.split("\n")[0]  # "Article: <title>"
        url_line = ""
        for line in article_chunk.split("\n"):
            if line.startswith("URL:"):
                url_line = line
                break

        # Body sub-chunks — each prefixed with title and URL for context
        sub_chunks = chunk_text(article_chunk, chunk_size=350, overlap=50)
        for i, sc in enumerate(sub_chunks):
            if i == 0:
                all_sub_chunks.append(sc)
            else:
                prefix = f"{title_line}\n"
                if url_line:
                    prefix += f"{url_line}\n"
                all_sub_chunks.append(f"{prefix}{sc}")

    if extra_entries:
        for label, text in extra_entries.items():
            if len(text.split()) > 300:
                all_sub_chunks.extend(chunk_text(text))
            else:
                all_sub_chunks.append(f"[{label}]\n{text}")

    if all_sub_chunks:
        kb.add_documents(all_sub_chunks)

    return kb
