"""
네이버 블로그 SEO 제목 생성기
- 검색량이 검증된 키워드 기반
- 클릭률을 높이는 후킹 문구 포함
- 네이버 상위노출 최적화 (50자 이내)
"""

import random
from dataclasses import dataclass
from typing import Optional


@dataclass
class BlogTitle:
    title: str
    keyword: str
    hook_type: str
    char_count: int
    seo_score: int
    reason: str


# ─────────────────────────────────────────────
# 후킹 문구 패턴 (타겟 페인포인트 기반)
# ─────────────────────────────────────────────

HOOK_PATTERNS = {
    "pain_agitate": [
        # 고통 자극 → 해결책 제시
        "{keyword}, 이것만 바꿔도 매출이 달라집니다",
        "상품은 있는데 안 팔린다면? {keyword} 문제입니다",
        "고객이 안 사는 진짜 이유 | {keyword} 체크리스트",
        "{keyword} 안 하면 계속 손해 봅니다",
        "문의는 오는데 구매는 없다면 {keyword}부터 점검하세요",
    ],
    "number_list": [
        # 숫자 리스트 → 구체성
        "{keyword} 잘 되는 곳 vs 안 되는 곳 차이 5가지",
        "매출 2배 만든 {keyword} 핵심 원칙 3가지",
        "{keyword} 제대로 하는 법 7단계 총정리",
        "1인 셀러가 꼭 알아야 할 {keyword} 체크포인트 10개",
        "{keyword}로 신뢰 올리는 방법 딱 4가지",
    ],
    "before_after": [
        # 전후 비교 → 변화 기대감
        "{keyword} 바꾸기 전후 | 매출 차이 실제 사례",
        "허접했던 {keyword}, 이렇게 바꿨더니 문의 폭주",
        "{keyword} 리뉴얼 후 달라진 것들 솔직 후기",
        "셀러 초보가 {keyword} 고치고 나서 생긴 일",
    ],
    "secret_reveal": [
        # 비밀 공개 → 희귀성
        "잘 파는 사람들이 {keyword}에서 쓰는 비밀 공식",
        "{keyword} 상위 1%만 아는 핵심 전략",
        "디자이너가 알려주는 {keyword} 절대 하지 말아야 할 것",
        "광고 없이 팔리는 {keyword}의 공통점",
        "매출 잘 나오는 {keyword} 구조, 이게 전부입니다",
    ],
    "mistake_warning": [
        # 실수 경고 → 손실 회피 심리
        "{keyword} 이렇게 하면 오히려 역효과납니다",
        "아직도 이런 {keyword} 쓰고 있으면 손해입니다",
        "90%가 모르는 {keyword} 치명적 실수",
        "{keyword} 혼자 하면 꼭 놓치는 것들",
        "비싼 돈 쓰기 전에 {keyword} 이것부터 확인하세요",
    ],
    "beginner_friendly": [
        # 초보 친화 → 진입장벽 낮춤
        "디자인 몰라도 되는 {keyword} 쉬운 설명",
        "창업 초보를 위한 {keyword} 기초부터 완전 정리",
        "{keyword} 처음이라면 이것만 알면 됩니다",
        "사장님도 이해하는 {keyword} 초보 가이드",
        "디자인 비용 아끼는 {keyword} 순서 총정리",
    ],
    "question_hook": [
        # 질문 형태 → 궁금증 유발
        "왜 내 {keyword}은 고객이 안 볼까요?",
        "{keyword}, 직접 하는 게 맞을까 맡기는 게 맞을까?",
        "내 {keyword} 어디서부터 잘못된 걸까요?",
        "{keyword} 잘 만들면 얼마나 달라질까요?",
    ],
    "urgency": [
        # 긴박감 → 즉시 행동 유도
        "지금 당장 바꿔야 할 {keyword} 포인트",
        "경쟁사보다 먼저 해야 하는 {keyword} 전략",
        "{keyword} 미루다 놓치는 것들, 지금 확인하세요",
    ],
}

# 서비스별 핵심 키워드 시드 (검색광고 API 조회 전 초기 시드)
SERVICE_SEED_KEYWORDS = {
    "상세페이지": [
        "상세페이지 디자인",
        "상세페이지 제작",
        "쇼핑몰 상세페이지",
        "스마트스토어 상세페이지",
        "제품 상세페이지",
        "상세페이지 잘 만드는 법",
        "상세페이지 구성요소",
        "판매용 상세페이지",
    ],
    "SNS_콘텐츠": [
        "SNS 콘텐츠 디자인",
        "인스타그램 콘텐츠 제작",
        "카드뉴스 제작",
        "SNS 마케팅 디자인",
        "인스타그램 홍보",
        "소셜미디어 콘텐츠",
    ],
    "인쇄물": [
        "홍보물 디자인",
        "전단지 디자인",
        "명함 디자인",
        "현수막 디자인",
        "리플렛 디자인",
        "인쇄물 제작",
    ],
    "마케팅_전략": [
        "1인 셀러 마케팅",
        "소자본 창업 마케팅",
        "구매전환율 높이는법",
        "온라인 판매 늘리기",
        "스마트스토어 매출",
        "네이버 스마트스토어",
    ],
}


def generate_titles(keyword: str, count: int = 5) -> list[BlogTitle]:
    """
    키워드로 SEO 최적화 제목 생성

    Args:
        keyword: 핵심 SEO 키워드
        count: 생성할 제목 수

    Returns:
        BlogTitle 객체 리스트 (SEO 점수 높은 순)
    """
    titles = []
    used_hooks = set()

    # 후킹 타입을 균등하게 사용
    hook_types = list(HOOK_PATTERNS.keys())
    random.shuffle(hook_types)

    for hook_type in hook_types:
        if len(titles) >= count:
            break
        if hook_type in used_hooks:
            continue

        patterns = HOOK_PATTERNS[hook_type]
        pattern = random.choice(patterns)
        title = pattern.format(keyword=keyword)

        char_count = len(title)
        seo_score = _calculate_seo_score(title, keyword, char_count)

        titles.append(BlogTitle(
            title=title,
            keyword=keyword,
            hook_type=hook_type,
            char_count=char_count,
            seo_score=seo_score,
            reason=_hook_type_reason(hook_type),
        ))
        used_hooks.add(hook_type)

    return sorted(titles, key=lambda x: x.seo_score, reverse=True)


def _calculate_seo_score(title: str, keyword: str, char_count: int) -> int:
    """
    제목 SEO 점수 계산 (0~100)

    기준:
    - 키워드가 앞부분(절반 이전)에 있으면 +30
    - 제목 길이 25~45자 범위이면 +20
    - 숫자 포함 시 +15
    - 물음표/느낌표 포함 시 +10
    - 50자 초과 시 -30 (네이버 노출 절단)
    """
    score = 50  # 기본점수

    keyword_pos = title.find(keyword)
    if keyword_pos != -1 and keyword_pos < len(title) // 2:
        score += 30

    if 25 <= char_count <= 45:
        score += 20
    elif char_count > 50:
        score -= 30

    if any(c.isdigit() for c in title):
        score += 15

    if "?" in title or "!" in title:
        score += 10

    return max(0, min(100, score))


def _hook_type_reason(hook_type: str) -> str:
    reasons = {
        "pain_agitate": "고통 자극 → 해결책 제시 (공감 유도, 클릭률 최상)",
        "number_list": "숫자 리스트 (구체성 부여, 읽기 쉬운 느낌)",
        "before_after": "전후 비교 (변화 기대감, 사례 기반 신뢰)",
        "secret_reveal": "비밀 공개 (희귀성·전문성 어필)",
        "mistake_warning": "실수 경고 (손실 회피 심리 자극)",
        "beginner_friendly": "초보 친화 (진입장벽 낮춤, 1인셀러 타겟)",
        "question_hook": "질문 형태 (궁금증 유발, 체류시간 증가)",
        "urgency": "긴박감 (즉시 행동 유도)",
    }
    return reasons.get(hook_type, "")


def print_titles(titles: list[BlogTitle]):
    """제목 목록 출력"""
    print(f"\n{'─'*65}")
    for i, t in enumerate(titles, 1):
        status = "✓ 최적" if t.seo_score >= 80 else ("△ 보통" if t.seo_score >= 60 else "✕ 개선필요")
        print(f"\n{i}. [{status} | {t.char_count}자 | SEO {t.seo_score}점]")
        print(f"   {t.title}")
        print(f"   → {t.reason}")
    print(f"{'─'*65}")


def generate_weekly_plan(seed_keywords: dict, posts_per_week: int = 10) -> dict:
    """
    주간 블로그 발행 계획 생성

    Args:
        seed_keywords: {카테고리: [키워드 리스트]}
        posts_per_week: 주간 발행 목표 수

    Returns:
        요일별 발행 계획
    """
    days = ["월", "화", "수", "목", "금", "토", "일"]
    plan = {day: [] for day in days}

    categories = list(seed_keywords.keys())
    post_count = 0

    for day in days:
        if post_count >= posts_per_week:
            break
        daily_count = 1 if post_count < posts_per_week - 3 else 2
        for _ in range(daily_count):
            if post_count >= posts_per_week:
                break
            cat = categories[post_count % len(categories)]
            keywords = seed_keywords[cat]
            keyword = keywords[post_count % len(keywords)]
            titles = generate_titles(keyword, count=3)
            plan[day].append({
                "category": cat,
                "keyword": keyword,
                "titles": titles,
            })
            post_count += 1

    return plan


if __name__ == "__main__":
    print("=" * 65)
    print("  네이버 블로그 SEO 제목 생성기")
    print("  대상: 디자인 서비스 필요한 사장님 / 1인 셀러")
    print("=" * 65)

    test_keywords = [
        "상세페이지 디자인",
        "스마트스토어 상세페이지",
        "SNS 콘텐츠 제작",
        "구매전환율 높이는법",
        "1인 셀러 마케팅",
    ]

    for kw in test_keywords:
        print(f"\n▶ 키워드: [{kw}]")
        titles = generate_titles(kw, count=5)
        print_titles(titles)
