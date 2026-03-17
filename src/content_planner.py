"""
주간 블로그 콘텐츠 기획 플래너
- 키워드 기반 발행 일정 관리
- 시리즈 / 단발성 기획 구분
- 네이버 SEO 체크리스트 포함
"""

import json
import os
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from typing import Optional

from title_generator import generate_titles, SERVICE_SEED_KEYWORDS, BlogTitle


@dataclass
class BlogPost:
    date: str
    weekday: str
    category: str
    post_type: str          # "series" | "standalone"
    series_name: Optional[str]
    series_no: Optional[int]
    keyword: str
    title: str
    seo_score: int
    hook_type: str
    content_outline: list[str]
    seo_checklist: list[str]
    status: str = "planned"  # planned | writing | done


@dataclass
class WeeklyPlan:
    week_start: str
    week_end: str
    total_posts: int
    posts: list[BlogPost] = field(default_factory=list)


# ─────────────────────────────────────────────
# 시리즈 기획 정의
# 타겟 페인포인트별 연속 콘텐츠
# ─────────────────────────────────────────────

SERIES_PLANS = [
    {
        "name": "안 팔리는 이유 시리즈",
        "description": "제품은 있는데 매출이 없는 사장님을 위한 진단 시리즈",
        "target_pain": "상품은 있는데 안 팔림",
        "posts": [
            ("상세페이지 디자인", "상세페이지가 매출을 결정하는 이유"),
            ("구매전환율", "구매전환율 낮은 상세페이지 공통점"),
            ("제품 사진", "제품 사진이 구매를 막는 경우"),
            ("상세페이지 구성", "잘 팔리는 상세페이지 구조 공식"),
            ("상세페이지 제작", "상세페이지 직접 만들기 vs 맡기기 비교"),
        ],
    },
    {
        "name": "1인 셀러 디자인 기초 시리즈",
        "description": "디자인을 처음 접하는 1인 셀러를 위한 입문 가이드",
        "target_pain": "뭐부터 해야 할지 모름",
        "posts": [
            ("온라인 판매 디자인", "온라인 판매 시작할 때 필요한 디자인 총정리"),
            ("스마트스토어 디자인", "스마트스토어 개설 시 필요한 디자인 목록"),
            ("SNS 콘텐츠 디자인", "인스타그램으로 판매할 때 필요한 디자인"),
            ("홍보물 디자인", "오프라인 홍보 시 필요한 인쇄물 종류"),
            ("디자인 비용", "디자인 외주 비용 현실적으로 알아보기"),
        ],
    },
    {
        "name": "문의는 오는데 안 사는 이유 시리즈",
        "description": "DM·문의는 있지만 구매로 이어지지 않는 문제 해결",
        "target_pain": "고객 문의는 있는데 구매 없음",
        "posts": [
            ("신뢰도 디자인", "고객이 구매를 망설이는 진짜 이유"),
            ("브랜드 디자인", "구매 결정을 돕는 신뢰 디자인 요소"),
            ("후기 활용", "리뷰·후기를 콘텐츠로 만드는 법"),
            ("가격 표현", "가격이 비싸 보이지 않는 디자인 전략"),
        ],
    },
]

# 단발성 기획 주제 풀
STANDALONE_TOPICS = [
    ("상세페이지 디자인", "standalone", None, None),
    ("SNS 콘텐츠 제작", "standalone", None, None),
    ("카드뉴스 제작", "standalone", None, None),
    ("홍보물 디자인", "standalone", None, None),
    ("스마트스토어 상세페이지", "standalone", None, None),
    ("1인 셀러 마케팅", "standalone", None, None),
    ("제품 상세페이지 제작", "standalone", None, None),
    ("인스타그램 디자인", "standalone", None, None),
    ("배너 디자인", "standalone", None, None),
    ("판매 디자인", "standalone", None, None),
]

# 네이버 SEO 체크리스트
NAVER_SEO_CHECKLIST = [
    "제목에 핵심 키워드 포함 (앞부분 배치)",
    "제목 50자 이내",
    "소제목(H3) 2~3개 이상 사용",
    "본문에 키워드 자연스럽게 3~5회 반복",
    "이미지 최소 3장 이상 (ALT 태그 키워드 포함)",
    "본문 1,500자 이상 (3,000자 권장)",
    "내부 링크 1~2개 삽입 (관련 포스팅 연결)",
    "태그 10~20개 (키워드 변형 포함)",
    "마지막 문단에 CTA(행동유도문) 포함",
    "발행 시간: 오전 9시~11시 또는 오후 7시~9시",
    "카테고리 분류 정확히",
    "공감·댓글 유도 문구 삽입",
]


def _content_outline(category: str, keyword: str) -> list[str]:
    """카테고리별 기본 콘텐츠 구성 아웃라인"""
    outlines = {
        "상세페이지": [
            f"1. {keyword}이 필요한 이유 (페인포인트 공감)",
            "2. 잘 되는 사례 vs 안 되는 사례 비교",
            "3. 핵심 구성 요소 설명 (이미지 포함)",
            "4. 직접 만들 때 체크사항",
            "5. 전문가에게 맡길 때 기준",
            "6. CTA: 포트폴리오 보러 가기 / 문의하기",
        ],
        "SNS_콘텐츠": [
            f"1. {keyword} 중요한 이유",
            "2. 플랫폼별 최적 콘텐츠 형식",
            "3. 잘 되는 콘텐츠 구조 분석",
            "4. 직접 제작 팁 (무료 툴 소개)",
            "5. 전문 제작 의뢰 시 고려사항",
            "6. CTA: 콘텐츠 제작 문의",
        ],
        "인쇄물": [
            f"1. {keyword} 언제 필요한가",
            "2. 종류별 활용 방법",
            "3. 효과적인 인쇄물 디자인 원칙",
            "4. 제작 비용 현실적 가이드",
            "5. 업체 선정 기준",
            "6. CTA: 인쇄물 디자인 포트폴리오 확인",
        ],
        "마케팅_전략": [
            f"1. {keyword} 현실적 문제 진단",
            "2. 성공한 1인 셀러들의 공통점",
            "3. 단계별 실행 전략",
            "4. 디자인이 마케팅에 미치는 영향",
            "5. 예산별 추천 액션",
            "6. CTA: 무료 디자인 상담 신청",
        ],
    }

    # 카테고리 매핑
    for key, outline in outlines.items():
        if key.replace("_", " ") in category or category in key:
            return outline

    # 기본 아웃라인
    return [
        f"1. {keyword} 개요 및 중요성",
        "2. 실제 사례 분석",
        "3. 핵심 전략 3가지",
        "4. 실행 체크리스트",
        "5. CTA: 포트폴리오 / 문의하기",
    ]


def create_weekly_plan(
    start_date: datetime,
    posts_per_week: int = 10,
    series_ratio: float = 0.5,
) -> WeeklyPlan:
    """
    주간 블로그 발행 계획 생성

    Args:
        start_date: 주 시작일 (월요일)
        posts_per_week: 주간 목표 발행 수
        series_ratio: 시리즈 글 비율 (0~1)

    Returns:
        WeeklyPlan 객체
    """
    end_date = start_date + timedelta(days=6)
    plan = WeeklyPlan(
        week_start=start_date.strftime("%Y-%m-%d"),
        week_end=end_date.strftime("%Y-%m-%d"),
        total_posts=posts_per_week,
    )

    # 요일별 발행 수 분배 (주 7일, 균등 분배)
    # 예: 10개 → 월~목 1개, 금~일 2개
    daily_schedule = _distribute_posts(posts_per_week)
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]

    # 시리즈 글 목록 수집
    series_posts_pool = _collect_series_posts(int(posts_per_week * series_ratio))
    standalone_pool = _collect_standalone_posts(posts_per_week - len(series_posts_pool))

    all_posts_data = series_posts_pool + standalone_pool
    random_order = list(range(len(all_posts_data)))

    post_idx = 0
    for day_offset, count in enumerate(daily_schedule):
        current_date = start_date + timedelta(days=day_offset)
        weekday = weekdays[day_offset]

        for _ in range(count):
            if post_idx >= len(all_posts_data):
                break

            item = all_posts_data[post_idx]
            keyword = item["keyword"]
            titles = generate_titles(keyword, count=3)
            best_title = titles[0] if titles else None

            if not best_title:
                post_idx += 1
                continue

            category = item.get("category", "일반")
            outline = _content_outline(category, keyword)

            blog_post = BlogPost(
                date=current_date.strftime("%Y-%m-%d"),
                weekday=weekday,
                category=category,
                post_type=item.get("post_type", "standalone"),
                series_name=item.get("series_name"),
                series_no=item.get("series_no"),
                keyword=keyword,
                title=best_title.title,
                seo_score=best_title.seo_score,
                hook_type=best_title.hook_type,
                content_outline=outline,
                seo_checklist=NAVER_SEO_CHECKLIST.copy(),
            )
            plan.posts.append(blog_post)
            post_idx += 1

    return plan


def _distribute_posts(total: int) -> list[int]:
    """7일에 걸쳐 발행 수 분배"""
    base = total // 7
    remainder = total % 7
    schedule = [base] * 7
    for i in range(remainder):
        schedule[-(i + 1)] += 1
    return schedule


def _collect_series_posts(count: int) -> list[dict]:
    """시리즈 글 수집"""
    posts = []
    series_idx = 0
    for series in SERIES_PLANS:
        for no, (keyword, _hint) in enumerate(series["posts"], 1):
            if len(posts) >= count:
                break
            posts.append({
                "keyword": keyword,
                "post_type": "series",
                "series_name": series["name"],
                "series_no": no,
                "category": _guess_category(keyword),
            })
        if len(posts) >= count:
            break
    return posts[:count]


def _collect_standalone_posts(count: int) -> list[dict]:
    """단발성 글 수집"""
    posts = []
    for keyword, post_type, _, _ in STANDALONE_TOPICS:
        if len(posts) >= count:
            break
        posts.append({
            "keyword": keyword,
            "post_type": "standalone",
            "series_name": None,
            "series_no": None,
            "category": _guess_category(keyword),
        })
    return posts[:count]


def _guess_category(keyword: str) -> str:
    if any(k in keyword for k in ["상세페이지", "쇼핑몰", "스마트스토어", "제품"]):
        return "상세페이지"
    elif any(k in keyword for k in ["SNS", "인스타", "카드뉴스", "콘텐츠"]):
        return "SNS_콘텐츠"
    elif any(k in keyword for k in ["인쇄", "전단지", "명함", "현수막", "리플렛", "홍보물"]):
        return "인쇄물"
    return "마케팅_전략"


def export_plan_to_json(plan: WeeklyPlan, output_dir: str = "output") -> str:
    """발행 계획을 JSON으로 저장"""
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{output_dir}/weekly_plan_{plan.week_start}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(asdict(plan), f, ensure_ascii=False, indent=2)
    return filename


def print_weekly_plan(plan: WeeklyPlan):
    """주간 계획 콘솔 출력"""
    print(f"\n{'='*70}")
    print(f"  📅 주간 블로그 발행 계획")
    print(f"  기간: {plan.week_start} ~ {plan.week_end}")
    print(f"  총 발행: {len(plan.posts)}개")
    print(f"{'='*70}")

    current_day = ""
    for post in plan.posts:
        if post.weekday != current_day:
            current_day = post.weekday
            print(f"\n[{post.date} ({post.weekday})]")

        type_label = f"[시리즈: {post.series_name} #{post.series_no}]" \
            if post.post_type == "series" else "[단발성]"
        seo_label = "✓ SEO최적" if post.seo_score >= 80 else "△ SEO보통"

        print(f"  {type_label}")
        print(f"  키워드: {post.keyword}")
        print(f"  제목: {post.title}")
        print(f"  카테고리: {post.category} | {seo_label} ({post.seo_score}점)")
        print()


if __name__ == "__main__":
    # 이번 주 월요일부터 시작
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())

    plan = create_weekly_plan(monday, posts_per_week=10)
    print_weekly_plan(plan)

    # JSON 저장
    output_file = export_plan_to_json(plan, output_dir="../output")
    print(f"\n[저장완료] {output_file}")
