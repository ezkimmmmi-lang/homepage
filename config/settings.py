"""
네이버 검색광고 API 설정
https://naver.github.io/searchad-apidoc/
"""

import os

# 네이버 검색광고 API 인증 정보
# 환경변수로 관리 (절대 코드에 하드코딩 금지)
NAVER_API_KEY = os.environ.get("NAVER_API_KEY", "")
NAVER_SECRET_KEY = os.environ.get("NAVER_SECRET_KEY", "")
NAVER_CUSTOMER_ID = os.environ.get("NAVER_CUSTOMER_ID", "")

# API 엔드포인트
NAVER_AD_API_BASE = "https://api.searchad.naver.com"

# 키워드 필터 기준
MIN_MONTHLY_SEARCH_PC = 100       # PC 월간 검색량 최소값
MIN_MONTHLY_SEARCH_MOBILE = 300   # 모바일 월간 검색량 최소값
MAX_COMPETITION_INDEX = 0.7       # 경쟁도 최대값 (0~1, 낮을수록 공략 용이)

# 블로그 운영 설정
BLOG_POSTS_PER_WEEK = 10
TARGET_DAILY_VISITORS = 200       # 목표 일일 방문자

# 디자인 서비스 핵심 카테고리
SERVICE_CATEGORIES = [
    "상세페이지 디자인",
    "홍보물 디자인",
    "인쇄물 디자인",
    "SNS 콘텐츠 디자인",
    "배너 디자인",
    "썸네일 디자인",
    "카드뉴스 제작",
    "스마트스토어 디자인",
    "쇼핑몰 상세페이지",
    "제품 상세페이지",
]

# 타겟 고객 페인포인트 키워드
PAIN_POINT_KEYWORDS = [
    "안팔리는 이유",
    "구매전환율 높이는법",
    "상세페이지 중요한 이유",
    "판매량 늘리는 방법",
    "고객 문의 없는 이유",
    "스마트스토어 매출 올리기",
    "제품 사진 중요성",
    "온라인 마케팅 디자인",
]
