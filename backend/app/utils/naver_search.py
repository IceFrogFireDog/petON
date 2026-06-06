"""네이버 검색 API 래퍼 (지역 + 블로그 검색).

키가 설정되어 있지 않으면 빈 리스트를 반환해 호출 측에서 안전하게 무시할 수 있다.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any

from app.core.config import settings


_LOCAL_API = "https://openapi.naver.com/v1/search/local.json"
_BLOG_API = "https://openapi.naver.com/v1/search/blog.json"

# <b>키워드</b> 같은 HTML 태그 제거용
_TAG_RE = re.compile(r"<[^>]+>")


def is_enabled() -> bool:
    return bool(settings.naver_client_id and settings.naver_client_secret)


def _request(url: str, params: dict[str, Any]) -> dict | None:
    if not is_enabled():
        return None
    qs = urllib.parse.urlencode(params)
    full_url = f"{url}?{qs}"
    req = urllib.request.Request(full_url)
    req.add_header("X-Naver-Client-Id", settings.naver_client_id)
    req.add_header("X-Naver-Client-Secret", settings.naver_client_secret)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = resp.read().decode("utf-8")
            return json.loads(data)
    except Exception as e:  # 네트워크/4xx/5xx 모두 흡수
        print(f"[naver_search] 요청 실패: {e}")
        return None


def _strip_tags(text: str | None) -> str:
    if not text:
        return ""
    return _TAG_RE.sub("", text)


def search_local(query: str, display: int = 3) -> list[dict]:
    """네이버 지역 검색. 병원 카테고리/설명을 가져오는 데 사용."""
    data = _request(_LOCAL_API, {"query": query, "display": display})
    if not data:
        return []
    items = data.get("items", [])
    return [
        {
            "title": _strip_tags(it.get("title")),
            "category": it.get("category", ""),
            "description": _strip_tags(it.get("description")),
            "address": it.get("address", ""),
            "road_address": it.get("roadAddress", ""),
            "telephone": it.get("telephone", ""),
        }
        for it in items
    ]


def search_blog(query: str, display: int = 10) -> list[dict]:
    """네이버 블로그 검색. 병원에 대한 후기/소개 텍스트를 모은다."""
    data = _request(_BLOG_API, {"query": query, "display": display, "sort": "sim"})
    if not data:
        return []
    items = data.get("items", [])
    return [
        {
            "title": _strip_tags(it.get("title")),
            "description": _strip_tags(it.get("description")),
            "link": it.get("link", ""),
        }
        for it in items
    ]


def aggregate_text(hospital_name: str, address: str | None = None) -> str:
    """병원 자동 분석에 쓸 텍스트를 모아 하나의 문자열로 반환."""
    queries = [hospital_name]
    if address:
        queries.append(f"{hospital_name} {address}")

    chunks: list[str] = []
    for q in queries:
        for item in search_local(q, display=3):
            chunks.append(item["title"])
            chunks.append(item["category"])
            chunks.append(item["description"])
        for item in search_blog(q, display=10):
            chunks.append(item["title"])
            chunks.append(item["description"])

    return " \n ".join(c for c in chunks if c)
