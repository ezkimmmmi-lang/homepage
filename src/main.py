"""
네이버 블로그 SEO 전략 도구 - 메인 실행 파일
디자인 서비스 판매를 위한 블로그 콘텐츠 기획 및 키워드 분석
"""

import sys
import os
import argparse
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from title_generator import generate_titles, print_titles, SERVICE_SEED_KEYWORDS
from content_planner import create_weekly_plan, print_weekly_plan, export_plan_to_json


def cmd_titles(args):
    """키워드 기반 제목 생성"""
    keyword = args.keyword
    count = getattr(args, "count", 8)
    print(f"\n▶ 키워드 [{keyword}] SEO 제목 생성 ({count}개)")
    titles = generate_titles(keyword, count=count)
    print_titles(titles)


def cmd_weekly(args):
    """주간 콘텐츠 계획 생성"""
    posts = getattr(args, "posts", 10)
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())

    plan = create_weekly_plan(monday, posts_per_week=posts)
    print_weekly_plan(plan)

    output_file = export_plan_to_json(plan, output_dir="output")
    print(f"\n[저장완료] {output_file}")


def cmd_keywords(args):
    """네이버 검색광고 API 키워드 조회"""
    try:
        from naver_keyword_api import search_keywords_for_topic, print_keyword_table
    except ImportError:
        print("[오류] naver_keyword_api 모듈을 로드할 수 없습니다.")
        return

    keyword = args.keyword
    results = search_keywords_for_topic(keyword)
    print_keyword_table(results)


def cmd_all_seeds(args):
    """서비스 핵심 키워드 시드 전체 제목 생성"""
    for category, keywords in SERVICE_SEED_KEYWORDS.items():
        print(f"\n{'='*65}")
        print(f"  카테고리: {category}")
        print(f"{'='*65}")
        for kw in keywords[:3]:  # 카테고리당 3개 키워드
            print(f"\n▶ 키워드: [{kw}]")
            titles = generate_titles(kw, count=3)
            print_titles(titles)


def main():
    parser = argparse.ArgumentParser(
        description="네이버 블로그 SEO 전략 도구 | 디자인 서비스 블로그 운영",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  # 키워드로 제목 생성
  python main.py titles --keyword "상세페이지 디자인" --count 8

  # 주간 콘텐츠 계획 생성 (10개)
  python main.py weekly --posts 10

  # 네이버 검색광고 API 키워드 조회 (API 키 필요)
  python main.py keywords --keyword "상세페이지 디자인"

  # 전체 서비스 카테고리 제목 생성
  python main.py seeds
        """,
    )

    subparsers = parser.add_subparsers(dest="command")

    # titles 명령
    p_titles = subparsers.add_parser("titles", help="키워드 기반 SEO 제목 생성")
    p_titles.add_argument("--keyword", "-k", required=True, help="핵심 SEO 키워드")
    p_titles.add_argument("--count", "-n", type=int, default=8, help="생성할 제목 수 (기본: 8)")
    p_titles.set_defaults(func=cmd_titles)

    # weekly 명령
    p_weekly = subparsers.add_parser("weekly", help="주간 콘텐츠 발행 계획 생성")
    p_weekly.add_argument("--posts", "-p", type=int, default=10, help="주간 발행 수 (기본: 10)")
    p_weekly.set_defaults(func=cmd_weekly)

    # keywords 명령
    p_keywords = subparsers.add_parser("keywords", help="네이버 검색광고 API 키워드 조회")
    p_keywords.add_argument("--keyword", "-k", required=True, help="조회할 키워드")
    p_keywords.set_defaults(func=cmd_keywords)

    # seeds 명령
    p_seeds = subparsers.add_parser("seeds", help="전체 서비스 카테고리 제목 생성")
    p_seeds.set_defaults(func=cmd_all_seeds)

    args = parser.parse_args()

    if not args.command:
        # 기본: 주간 계획 + 샘플 제목 출력
        print("\n" + "="*65)
        print("  네이버 블로그 SEO 전략 도구")
        print("  디자인 서비스 판매 블로그 | 목표: 일 100~300 방문자")
        print("="*65)

        print("\n[샘플] 핵심 키워드 SEO 제목")
        sample_keywords = ["상세페이지 디자인", "구매전환율 높이는법", "1인 셀러 마케팅"]
        for kw in sample_keywords:
            print(f"\n▶ [{kw}]")
            titles = generate_titles(kw, count=4)
            print_titles(titles)

        print("\n" + "="*65)
        print("[주간 콘텐츠 계획]")
        today = datetime.now()
        monday = today - timedelta(days=today.weekday())
        plan = create_weekly_plan(monday, posts_per_week=10)
        print_weekly_plan(plan)

        return

    args.func(args)


if __name__ == "__main__":
    main()
