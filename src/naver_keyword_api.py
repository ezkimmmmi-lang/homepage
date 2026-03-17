"""
네이버 검색광고 API 연동 모듈
관련 키워드 통계 조회 (RelKwdStat)
"""

import os
import sys
import time
import hmac
import hashlib
import base64
import json
import urllib.request
import urllib.parse
from datetime import datetime
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import (
    NAVER_API_KEY, NAVER_SECRET_KEY, NAVER_CUSTOMER_ID,
    NAVER_AD_API_BASE, MIN_MONTHLY_SEARCH_PC,
    MIN_MONTHLY_SEARCH_MOBILE, MAX_COMPETITION_INDEX
)


def _generate_signature(timestamp: str, method: str, path: str, secret_key: str) -> str:
    """HMAC-SHA256 서명 생성"""
    message = f"{timestamp}.{method}.{path}"
    signature = hmac.new(
        secret_key.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256
    ).digest()
    return base64.b64encode(signature).decode("utf-8")


def _get_headers(method: str, path: str) -> dict:
    """API 요청 헤더 생성"""
    timestamp = str(int(time.time() * 1000))
    signature = _generate_signature(timestamp, method, path, NAVER_SECRET_KEY)
    return {
        "Content-Type": "application/json; charset=UTF-8",
        "X-Timestamp": timestamp,
        "X-API-KEY": NAVER_API_KEY,
        "X-Customer": NAVER_CUSTOMER_ID,
        "X-Signature": signature,
    }


def get_keyword_stats(keywords: list[str], show_detail: int = 1) -> Optional[list[dict]]:
    """
    키워드 월간 검색량 및 경쟁도 조회

    Args:
        keywords: 조회할 키워드 목록 (최대 5개)
        show_detail: 1=상세조회, 0=간단조회

    Returns:
        키워드 통계 데이터 리스트
    """
    if not all([NAVER_API_KEY, NAVER_SECRET_KEY, NAVER_CUSTOMER_ID]):
        print("[경고] 네이버 검색광고 API 인증 정보가 설정되지 않았습니다.")
        print("  환경변수를 설정하세요: NAVER_API_KEY, NAVER_SECRET_KEY, NAVER_CUSTOMER_ID")
        return None

    path = "/keywordstool"
    params = {
        "showDetail": show_detail,
        "hintKeywords": ",".join(keywords[:5]),
    }
    query_string = urllib.parse.urlencode(params)
    full_path = f"{path}?{query_string}"

    url = f"{NAVER_AD_API_BASE}{full_path}"
    headers = _get_headers("GET", full_path)

    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("keywordList", [])
    except urllib.error.HTTPError as e:
        print(f"[API 오류] HTTP {e.code}: {e.read().decode('utf-8')}")
        return None
    except Exception as e:
        print(f"[오류] {e}")
        return None


def filter_keywords(keyword_list: list[dict]) -> list[dict]:
    """
    검색량 및 경쟁도 기준으로 키워드 필터링
    SEO 공략 가능한 키워드만 추출
    """
    filtered = []
    for kw in keyword_list:
        pc_search = kw.get("monthlyPcQcCnt", 0)
        mobile_search = kw.get("monthlyMobileQcCnt", 0)
        competition = kw.get("compIdx", 1.0)  # 경쟁도 지수

        # 검색량 '<10' 처리
        if isinstance(pc_search, str):
            pc_search = 5 if pc_search == "<10" else 0
        if isinstance(mobile_search, str):
            mobile_search = 5 if mobile_search == "<10" else 0

        total_search = pc_search + mobile_search

        if (pc_search >= MIN_MONTHLY_SEARCH_PC or
                mobile_search >= MIN_MONTHLY_SEARCH_MOBILE) and \
                competition <= MAX_COMPETITION_INDEX:
            filtered.append({
                "keyword": kw.get("relKeyword", ""),
                "pc_monthly": pc_search,
                "mobile_monthly": mobile_search,
                "total_monthly": total_search,
                "competition": competition,
                "competition_label": _competition_label(competition),
                "score": _keyword_score(pc_search, mobile_search, competition),
            })

    return sorted(filtered, key=lambda x: x["score"], reverse=True)


def _competition_label(comp: float) -> str:
    if comp <= 0.3:
        return "낮음"
    elif comp <= 0.6:
        return "중간"
    else:
        return "높음"


def _keyword_score(pc: int, mobile: int, competition: float) -> float:
    """키워드 우선순위 점수 (검색량 높고 경쟁도 낮을수록 높음)"""
    total = pc + mobile
    return total * (1 - competition)


def search_keywords_for_topic(topic: str) -> list[dict]:
    """특정 주제에 대한 관련 키워드 조회 및 필터링"""
    print(f"\n[키워드 조회] '{topic}' 관련 키워드 검색 중...")
    raw = get_keyword_stats([topic])
    if raw is None:
        return []
    filtered = filter_keywords(raw)
    print(f"  → 전체 {len(raw)}개 중 SEO 공략 가능 {len(filtered)}개 추출")
    return filtered


def print_keyword_table(keywords: list[dict], top_n: int = 20):
    """키워드 통계 테이블 출력"""
    if not keywords:
        print("  결과 없음")
        return

    print(f"\n{'키워드':<25} {'PC월검색':>8} {'MO월검색':>8} {'합계':>8} {'경쟁도':>6} {'점수':>8}")
    print("-" * 70)
    for kw in keywords[:top_n]:
        print(
            f"{kw['keyword']:<25} "
            f"{kw['pc_monthly']:>8,} "
            f"{kw['mobile_monthly']:>8,} "
            f"{kw['total_monthly']:>8,} "
            f"{kw['competition_label']:>6} "
            f"{kw['score']:>8.0f}"
        )


if __name__ == "__main__":
    # 사용 예시
    topics = ["상세페이지 디자인", "스마트스토어 디자인", "SNS 콘텐츠 제작"]
    for topic in topics:
        results = search_keywords_for_topic(topic)
        print_keyword_table(results)
