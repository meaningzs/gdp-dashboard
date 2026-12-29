# :earth_americas: GDP dashboard

A Streamlit app for exploring GDP data from the [World Bank Open Data](https://data.worldbank.org/) website — pick countries and years, see GDP over time, and compare growth at a glance.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://gdp-dashboard-template.streamlit.app/)

## What it does

- World Bank GDP data, 1960–2022, from a local CSV — no API key needed
- Year-range slider and country multi-select
- Line chart of GDP over time, coloured by country
- Per-country metrics: GDP in the selected year and growth vs. the start year
- Runs anywhere: plain Python, Docker, or Docker Compose, with a health check

### How to run it on your own machine

1. Install the requirements

   ```
   $ pip install -r requirements.txt
   ```

2. Run the app

   ```
   $ streamlit run streamlit_app.py
   ```

## 수업용 페이지: 해외 진로 & 창업 시장 탐색기

`pages/1_해외진로_창업시장_탐색기.py` — 기술·가정 수업(진로와 생애 설계, 창업과 기업가정신)용 인터랙티브 페이지입니다. 앱 실행 후 왼쪽 사이드바에서 선택합니다.

- **① 해외 진로:** 관심 나라(최대 4개)의 GDP, 세계 순위, 최근 10년 성장률을 비교하고, 언어·문화·희망 직업 점수를 더해 종합 순위와 진로 탐색 카드(txt)를 만듭니다.
- **② 창업 시장 크기:** 창업 아이템의 시장을 TAM → SAM → SOM 비율로 좁혀 나라별 예상 매출(달러·원화)을 비교하고 시장성 분석 카드(txt)를 내려받습니다.
- **📘 개념 도움말:** GDP의 뜻과 명목 GDP 자료의 한계, TAM/SAM/SOM, 토론 질문.

## 서버 운영

Streamlit 앱(`streamlit_app.py`)이며 기본 포트는 **8501** 입니다. 헬스체크 엔드포인트: `GET /_stcore/health` → `ok`.

### Docker Compose (권장)

```bash
docker compose up -d --build
# 호스트 포트를 바꾸려면: HOST_PORT=8080 docker compose up -d --build
curl http://localhost:8501/_stcore/health
```

### Docker 단독

```bash
docker build -t gdp-dashboard .
docker run -d -p 8501:8501 --name gdp-dashboard gdp-dashboard
```

이미지에는 `HEALTHCHECK`가 포함되어 있어 `docker ps`에서 상태(healthy/unhealthy)를 확인할 수 있습니다.

### Docker 없이 실행

```bash
./serve.sh               # .venv 생성 후 의존성 설치, 0.0.0.0:8501 에서 실행
PORT=8080 ./serve.sh     # 포트 변경
SKIP_VENV=1 ./serve.sh   # 가상환경 없이 현재 Python 사용
```

### 환경 변수 / 비밀값

현재 앱은 비밀값(API 키 등)이 필요하지 않습니다. 추후 필요해지면 저장소에 커밋하지 말고
환경 변수나 `.env` 파일(`.gitignore`/`.dockerignore`에 포함됨)로 주입하세요.

## About the builder

Yoomin Kim builds and ships AI tools end to end — from data apps like this one to a deployed multi-model assistant (Flask, Render, Supabase, GitHub Actions) that works across ChatGPT, Claude, and Gemini, and automates publishing to Naver Blog and Threads. A teacher building edtech tools that put AI to work in real classrooms.
