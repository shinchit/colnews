import logging

import nh3

logger = logging.getLogger(__name__)

# summarizer のプロンプトと変換処理が出力するタグと、簡単な強調だけを許可する
ALLOWED_TAGS = {"h2", "h3", "p", "ul", "ol", "li", "a", "strong", "em", "b", "i", "br"}


def sanitize_digest(digest: str, article_urls: list[str]) -> str:
    """LLM が生成した HTML を無害化する。

    記事のタイトルや説明は外部の入力なので、LLM の出力も信頼できない。
    許可したタグだけを残し、リンク先は取得した記事の URL に限定する。
    """
    allowed_urls = {url.strip() for url in article_urls}

    def keep_known_links(tag: str, attribute: str, value: str) -> str | None:
        if value.strip() in allowed_urls:
            return value
        logger.warning("sanitize: removed a link that is not in the fetched articles")
        return None

    return nh3.clean(
        digest,
        tags=ALLOWED_TAGS,
        attributes={"a": {"href"}},
        attribute_filter=keep_known_links,
        url_schemes={"http", "https"},
        link_rel=None,
    )
