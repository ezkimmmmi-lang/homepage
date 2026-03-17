# 네이버 블로그 SEO 전략 도구
**디자인 서비스 블로그 | 1인 셀러·사장님 타겟 | 일 100~300 방문자 목표**

---

## 개요

상세페이지·SNS 콘텐츠·인쇄물 디자인을 판매하는 포트폴리오 블로그 운영을 위한
네이버 SEO 최적화 도구입니다.

- **네이버 검색광고 API** 연동 → 검색량 검증된 키워드만 사용
- **후킹 제목 자동 생성** → 상위노출 시 클릭률 극대화
- **주간 콘텐츠 계획** → 시리즈·단발성 균형 발행

---

## 구조

```
homepage/
├── src/
│   ├── main.py                  # 메인 실행 파일
│   ├── naver_keyword_api.py     # 네이버 검색광고 API 연동
│   ├── title_generator.py       # SEO 제목 + 후킹 문구 생성
│   └── content_planner.py       # 주간 콘텐츠 발행 계획
├── config/
│   └── settings.py              # API 설정, 키워드 필터 기준
├── templates/
│   ├── blog_post_template.md    # 포스팅 작성 템플릿
│   └── naver_seo_guide.md       # 네이버 SEO 가이드
├── output/                      # 생성된 주간 계획 JSON 저장
├── .env.example                 # API 키 환경변수 예시
└── requirements.txt
```

---

## 빠른 시작

### 1. API 키 설정 (네이버 검색광고 API)
```bash
cp .env.example .env
# .env 파일에 실제 API 키 입력
export NAVER_API_KEY="..."
export NAVER_SECRET_KEY="..."
export NAVER_CUSTOMER_ID="..."
```

### 2. 제목 생성
```bash
cd src
python main.py titles --keyword "상세페이지 디자인" --count 8
```

### 3. 주간 콘텐츠 계획 생성
```bash
python main.py weekly --posts 10
```

### 4. 키워드 검색량 조회 (API 키 필요)
```bash
python main.py keywords --keyword "스마트스토어 상세페이지"
```

### 5. 전체 서비스 카테고리 제목 샘플
```bash
python main.py seeds
```

### 6. 기본 실행 (샘플 전체 출력)
```bash
python main.py
```

---

## 후킹 제목 패턴

| 패턴 | 설명 | 예시 |
|------|------|------|
| `pain_agitate` | 고통 자극 → 해결책 | "상품은 있는데 안 팔린다면? 상세페이지 디자인 문제입니다" |
| `number_list` | 숫자 리스트 | "매출 2배 만든 상세페이지 핵심 원칙 3가지" |
| `before_after` | 전후 비교 | "상세페이지 바꾸기 전후 매출 차이 실제 사례" |
| `secret_reveal` | 비밀 공개 | "잘 파는 셀러가 상세페이지에서 쓰는 비밀 공식" |
| `mistake_warning` | 실수 경고 | "90%가 모르는 상세페이지 치명적 실수" |
| `beginner_friendly` | 초보 친화 | "사장님도 이해하는 상세페이지 디자인 초보 가이드" |
| `question_hook` | 질문 형태 | "왜 내 상세페이지는 고객이 안 볼까요?" |
| `urgency` | 긴박감 | "지금 당장 바꿔야 할 상세페이지 디자인 포인트" |

---

## 키워드 필터 기준 (`config/settings.py`)

| 기준 | 값 | 설명 |
|------|----|------|
| PC 최소 검색량 | 100회/월 | 이하 키워드 제외 |
| 모바일 최소 검색량 | 300회/월 | 이하 키워드 제외 |
| 경쟁도 최대 | 0.7 | 이상 키워드 제외 |

---

## 타겟 고객

| 상황 | 타겟 |
|------|------|
| 상품은 있는데 안 팔림 | 1인 셀러, 스마트스토어 운영자 |
| 문의는 있는데 구매 없음 | 온라인 쇼핑몰 사장님 |
| 아예 문의가 없음 | 창업 초보, 오프라인 매장 온라인 전환 |
| 뭐부터 해야 할지 모름 | 디자인 비전공 사장님 |
