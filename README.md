# 트렌드 매거진 통합 편집실

[통합 편집실 열기](https://eternalolive.github.io/trend-magazine/) · [일일 운영 절차](OPERATIONS.md) · [결정과 이유](DECISIONS.md) · [화면별 보관 기록](SCREEN_DECISIONS.md)

## 작업을 이어받을 때

1. [일일 운영 절차](OPERATIONS.md)에서 목표일과 결과물 범위를 확인한다. 인스타그램 참고 계정의 실제 글에서 출발해 [소재 판정 기준](data/criteria.md)을 적용한다.
2. [12월 23일 판정표](output/dec23/review/판정.md)와 [캡션·출처 기록](output/dec23/review/캡션과출처.md)을 회차 기록의 예시로 쓴다.
3. [최종 검수](roles/05_최종검수.md)에 따라 실제 표지와 캡션을 확인하고 수정 후 재검사한다. 새 날짜는 기존 화면에 데이터로 추가한다.

GitHub Pages는 저장된 회차를 보여준다. 소재 평가, 이미지 승인, 사진 순서와 검토 메모는 접속한 브라우저에만 저장되며 다른 사용자와 공유되지 않는다. 수집과 원고 재생성은 로컬에서 진행한다. 공개 저장소에 올린 파일과 과거 커밋은 누구나 볼 수 있으므로 로그인 정보, 개인 메모, 비공개 자료를 커밋하지 않는다.

## 통합 편집실 실행

Python 3.10 이상으로 저장소 루트에서 `python -B desk.py`를 실행하고 [편집실](http://127.0.0.1:8781/)을 연다. Windows에서는 `py -3 -B desk.py`도 가능하다. 기존 회차를 열 때는 API 키나 인스타그램 로그인이 필요 없다.

이 저장소에는 인스타그램 소재, 트위터 조회용 스냅샷, 게시물과 사진 검토 자료가 포함된다. 자료별 출처와 사용 조건은 [갤러리 운영 안내](GALLERY.md)를 참고한다. 검토용 사진의 재사용 허가는 별도로 확인한다.

인스타 매거진 **"이번 주 세상에서 뜬 것"** 의 주간 자료조사 도구.

- 타깃: 20~30대, 소비·문화에 관심 많은 층
- 톤: 가볍고 감각적
- 방식: **책상 큐레이션** (행사 현장 취재·직캠은 하지 않음)

## 주간 리서치 도구 구조

```
config/filters.yaml   필터링·점수제·주간 구성 규칙 (레퍼런스 5개 계정 분석 반영)
config/sources.yaml   수집 소스 (RSS, 네이버 뉴스 API)
trendmag/collect.py   수집
trendmag/score.py     클러스터링·점수화·TOP 5 선별
run_weekly.py         주간 실행 → output/YYYY-MM-DD/report.md
```

## 주간 리서치 실행

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # 최초 1회
cp .env.example .env                                                   # 네이버 API 키 입력(선택)
.venv/bin/python run_weekly.py --days 7
```

네이버 키가 없으면 RSS 소스만으로 실행된다.

## 인스타그램 참고 계정 수집

```bash
.venv/bin/pip install -r requirements.txt playwright
.venv/bin/python ig_login.py      # 최초 1회: 뜨는 크롬 창에서 직접 로그인 (.ig_profile 에 세션 저장)
.venv/bin/python collect_ig.py    # 참고 계정의 새 게시물 → data/instagram.json
.venv/bin/python -B desk.py       # 통합 편집실 열기
```

계정은 [설정](config/sources.yaml)의 `instagram.accounts`에서 관리한다. 현재 11개다. 설정의 `per_account: 24`는 [수집 명령](collect_ig.py)에서 전달하지 않는다. [수집 함수](trendmag/instagram.py)의 기본 상한은 계정당 100건이며, 실제 건수는 노출 범위와 시점에 따라 다르다. [수집·판정 방법](roles/01_리서치.md)을 참조한다.

## 파이프라인 (RSS·네이버 뉴스 주간 리포트)

수집 → 제목 토큰 기반 클러스터링 → 점수화(소스 교차·실체 정보·타깃 관련성·시의성·자료 완성 가능성) → 제외/감점 → 구성 규칙(셀럽 최대 2, 패션·뷰티/라이프 최소 1, 시즌 슬롯 1) → TOP 5

## 주간 리포트 원칙

- 커뮤니티·SNS·타 매거진은 **"무엇이 화제인가" 신호**로만 사용. 문장·이미지는 가져오지 않는다.
- TOP 5는 공식 출처(브랜드 발표·보도자료)로 교차 검증 후 작성한다.
- 열애·루머·사생활, 정치·사건사고는 제외. 순수 테크는 테크 매거진으로 이관.
- 협찬을 받으면 `#광고` 표기 (표시광고법).

## 채널별 현재 범위

인스타그램 일일 선별과 RSS·네이버 주간 리포트는 따로 실행한다. 편집실에서 트위터 저장 자료를 조회하고 관심 소재를 담을 수 있다. X 실시간 수집과 커뮤니티 자동 교차 판정은 이 저장소의 일일 실행에 연결돼 있지 않다.

## Gemini 검수

기존 리포트 검수용 명령이다. 갤러리 빌드에서 자동 실행되지 않으며, 표지 실물과 캡션의 필수 재검수는 별도로 진행한다. 키는 `.env` 의 `GEMINI_API_KEY` (git 제외).

```bash
.venv/bin/python gemini_review.py 초안.md --task "작업 목적" [--criteria roles/02_에디터_캡션.md]
```

## 역할별 작업 기준

| 역할 | 문서 | 내용 |
|---|---|---|
| 공용 | [roles/00_브랜드_톤앤매너.md](roles/00_브랜드_톤앤매너.md) | 독자·목소리·표기·금지 표현 등 모든 제작물의 공통 기준 |
| 리서치 | [roles/01_리서치.md](roles/01_리서치.md) | 매거진 계정 이슈 클리핑, 추천/제외 기준 |
| 에디터 · 카피 | [roles/02_에디터_카피.md](roles/02_에디터_카피.md) | 카드 제목 기준 |
| 에디터 · 캡션 | [roles/02_에디터_캡션.md](roles/02_에디터_캡션.md) | 인스타 캡션 기준 |
| 디자이너 | [roles/03_디자이너.md](roles/03_디자이너.md) | T1 표지·사진 교체·후속 장 구성 |
| 이미지 리서치 | [roles/04_이미지리서치.md](roles/04_이미지리서치.md) | 원출처 추적·후보 비교·사용 조건 |
| 최종 검수 | [roles/05_최종검수.md](roles/05_최종검수.md) | 실제 출력 검사·수정·재평가·완료 조건 |
| 디자인 | [design/DESIGN.md](design/DESIGN.md) · [tokens.css](design/tokens.css) | 검수·평가 *화면*의 색·글자·모서리·부품 규칙 (카드 자체는 디자이너 문서) |

[현재 검토본](output/gallery/)과 [이전 카드뉴스 시안](cardnews/)을 구분한다. [편집실 사용법과 배포](GALLERY.md)에서 다음 회차의 입력 구조를 확인한다.

### 인스타그램 사진형 게시물 기본 원칙

- 표지는 `cardnews/2026-12-10/cards_v2`의 T1을 기본으로 한다. 1080×1350 전체 사진 위에 하단 그라데이션과 흰색 가운데 정렬 두 줄 제목을 쓴다.
- 참고 계정과 같은 컷을 찾는 것보다 소재에 맞는 실사진을 우선한다. 자체 제작 이미지나 AI 생성 이미지로 자동 대체하지 않는다.
- 다음 장은 문구 없는 관련 사진으로 구성하고 상세 정보는 캡션에 담는다. 과거 공연은 촬영 맥락을 표시한다. 사진별 출처, 촬영자, 사용 허가 상태를 구분해 기록한다.
- 〈슬립〉 시안은 `cardnews/render_photo.py`와 `output/sleep-2027/cover-review/`에 있다. 재실행에는 원본 두 장과 이전 캡션, Chrome이 필요하다.
