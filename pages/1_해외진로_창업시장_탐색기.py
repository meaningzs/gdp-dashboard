"""해외 진로 & 창업 시장 탐색기 (기술·가정 수업용)

data/gdp_data.csv (세계은행 명목 GDP, 미국 달러 기준, 1960~2022)를 사용해
1) 관심 있는 나라의 경제 규모·성장세를 비교해 진로 탐색 카드를 만들고,
2) 창업 아이템을 그 나라에 수출한다고 가정해 시장 크기(TAM·SAM·SOM)를 추정한다.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="해외 진로 & 창업 시장 탐색기", page_icon="🌏", layout="wide")

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "gdp_data.csv"
MIN_YEAR, MAX_YEAR = 1960, 2022

# 세계은행 데이터에 섞여 있는 지역·소득그룹 합계 코드 (개별 국가가 아님)
AGGREGATE_CODES = {
    "AFE", "AFW", "ARB", "CEB", "CSS", "EAP", "EAR", "EAS", "ECA", "ECS", "EMU",
    "EUU", "FCS", "HIC", "HPC", "IBD", "IBT", "IDA", "IDB", "IDX", "INX", "LAC",
    "LCN", "LDC", "LIC", "LMC", "LMY", "LTE", "MEA", "MIC", "MNA", "NAC", "OED",
    "OSS", "PRE", "PSS", "PST", "SAS", "SSA", "SSF", "SST", "TEA", "TEC", "TLA",
    "TMN", "TSA", "TSS", "UMC", "WLD",
}

KOREAN_NAMES = {
    "KOR": "대한민국", "USA": "미국", "JPN": "일본", "CHN": "중국", "VNM": "베트남",
    "DEU": "독일", "FRA": "프랑스", "GBR": "영국", "ITA": "이탈리아", "ESP": "스페인",
    "CAN": "캐나다", "AUS": "호주", "NZL": "뉴질랜드", "SGP": "싱가포르", "HKG": "홍콩",
    "TWN": "대만", "IND": "인도", "IDN": "인도네시아", "THA": "태국", "MYS": "말레이시아",
    "PHL": "필리핀", "MNG": "몽골", "KHM": "캄보디아", "LAO": "라오스", "MMR": "미얀마",
    "BGD": "방글라데시", "PAK": "파키스탄", "NPL": "네팔", "LKA": "스리랑카",
    "UZB": "우즈베키스탄", "KAZ": "카자흐스탄", "RUS": "러시아", "UKR": "우크라이나",
    "POL": "폴란드", "CZE": "체코", "HUN": "헝가리", "NLD": "네덜란드", "BEL": "벨기에",
    "CHE": "스위스", "AUT": "오스트리아", "SWE": "스웨덴", "NOR": "노르웨이",
    "DNK": "덴마크", "FIN": "핀란드", "IRL": "아일랜드", "PRT": "포르투갈",
    "GRC": "그리스", "TUR": "튀르키예", "ISR": "이스라엘", "SAU": "사우디아라비아",
    "ARE": "아랍에미리트", "QAT": "카타르", "EGY": "이집트", "ZAF": "남아프리카공화국",
    "NGA": "나이지리아", "KEN": "케냐", "ETH": "에티오피아", "MAR": "모로코",
    "MEX": "멕시코", "BRA": "브라질", "ARG": "아르헨티나", "CHL": "칠레",
    "COL": "콜롬비아", "PER": "페루", "CUB": "쿠바",
}

DEFAULT_COUNTRIES = ["USA", "JPN", "VNM"]


# -----------------------------------------------------------------------------
# 데이터


@st.cache_data
def load_data():
    raw = pd.read_csv(DATA_FILE)
    raw = raw[~raw["Country Code"].isin(AGGREGATE_CODES)].copy()
    raw["표시이름"] = raw.apply(
        lambda r: f"{KOREAN_NAMES[r['Country Code']]} ({r['Country Name']})"
        if r["Country Code"] in KOREAN_NAMES
        else r["Country Name"],
        axis=1,
    )
    years = [str(y) for y in range(MIN_YEAR, MAX_YEAR + 1)]
    long = raw.melt(["Country Code", "표시이름"], years, "연도", "GDP")
    long["연도"] = long["연도"].astype(int)
    long = long.dropna(subset=["GDP"])
    return long


def latest_value(df, code):
    """해당 나라의 가장 최근 GDP와 그 연도."""
    rows = df[df["Country Code"] == code].sort_values("연도")
    if rows.empty:
        return None, None
    last = rows.iloc[-1]
    return float(last["GDP"]), int(last["연도"])


def cagr(df, code, years=10):
    """최근 N년 연평균 성장률(%)."""
    rows = df[df["Country Code"] == code].set_index("연도")["GDP"]
    if rows.empty:
        return None
    end_year = rows.index.max()
    start_year = end_year - years
    if start_year not in rows.index or rows[start_year] <= 0:
        return None
    return ((rows[end_year] / rows[start_year]) ** (1 / years) - 1) * 100


def fmt_usd(x):
    if x is None:
        return "-"
    if x >= 1e12:
        return f"{x / 1e12:,.2f}조 달러"
    if x >= 1e8:
        return f"{x / 1e8:,.0f}억 달러"
    if x >= 1e4:
        return f"{x / 1e4:,.0f}만 달러"
    return f"{x:,.0f} 달러"


def fmt_krw(x):
    if x is None:
        return "-"
    if x >= 1e12:
        return f"약 {x / 1e12:,.1f}조 원"
    if x >= 1e8:
        return f"약 {x / 1e8:,.0f}억 원"
    if x >= 1e4:
        return f"약 {x / 1e4:,.0f}만 원"
    return f"약 {x:,.0f}원"


def size_score(rank, total):
    """세계 순위를 1~5점으로."""
    pct = rank / total
    if pct <= 0.05:
        return 5
    if pct <= 0.15:
        return 4
    if pct <= 0.35:
        return 3
    if pct <= 0.6:
        return 2
    return 1


def growth_label(g):
    if g is None:
        return "자료 부족", 1
    if g >= 5:
        return "빠르게 성장 🚀", 5
    if g >= 3:
        return "꾸준히 성장 📈", 4
    if g >= 1:
        return "완만한 성장 ➡️", 3
    if g >= 0:
        return "거의 정체 ⏸️", 2
    return "감소 📉", 1


df = load_data()
names = df.drop_duplicates("Country Code").set_index("Country Code")["표시이름"].to_dict()
code_by_name = {v: k for k, v in names.items()}

# 최신 연도 기준 세계 순위
latest_year = int(df["연도"].max())
latest = df[df["연도"] == latest_year].sort_values("GDP", ascending=False).reset_index(drop=True)
rank_of = {c: i + 1 for i, c in enumerate(latest["Country Code"])}
total_countries = len(latest)

# -----------------------------------------------------------------------------
# 화면

st.title("🌏 해외 진로 & 창업 시장 탐색기")
st.caption(
    "기술·가정 | 진로와 생애 설계 · 창업과 기업가정신 — "
    f"세계은행 명목 GDP(미국 달러) {MIN_YEAR}~{MAX_YEAR}년 자료 사용"
)

with st.sidebar:
    st.header("⚙️ 설정")
    sorted_names = sorted(names.values())
    picked = st.multiselect(
        "관심 있는 나라 (최대 4개)",
        sorted_names,
        default=[names[c] for c in DEFAULT_COUNTRIES if c in names],
        max_selections=4,
    )
    rate = st.number_input("환율 (1달러 = ? 원)", min_value=500, max_value=3000, value=1300, step=10)
    st.info("한국어 이름이 없는 나라는 영어 이름으로 나와요. 검색창에 영어로 입력해 보세요.")

codes = [code_by_name[n] for n in picked]

tab1, tab2, tab3 = st.tabs(["① 해외 진로: 나라 고르기", "② 창업: 시장 크기 재기", "📘 개념 도움말"])

# --- ① 해외 진로 -------------------------------------------------------------
with tab1:
    if not codes:
        st.warning("왼쪽에서 나라를 1개 이상 골라 주세요.")
    else:
        st.subheader("1단계. 경제 규모와 성장세 살펴보기")
        cols = st.columns(len(codes))
        info = {}
        for col, code in zip(cols, codes):
            gdp, year = latest_value(df, code)
            g = cagr(df, code)
            label, g_score = growth_label(g)
            rank = rank_of.get(code)
            s_score = size_score(rank, total_countries) if rank else 1
            info[code] = dict(gdp=gdp, year=year, g=g, label=label, g_score=g_score, rank=rank, s_score=s_score)
            with col:
                st.markdown(f"#### {names[code]}")
                st.metric(f"GDP ({year}년)", fmt_usd(gdp))
                st.caption(fmt_krw(gdp * rate) if gdp else "")
                st.write(f"세계 순위: **{rank}위** / {total_countries}개국" if rank else "순위: 최신 자료 없음")
                st.write(f"최근 10년 연평균 성장률: **{g:.1f}%**" if g is not None else "성장률: 자료 부족")
                st.write(f"성장세: {label}")

        y0, y1 = st.slider("그래프 연도 범위", MIN_YEAR, MAX_YEAR, (1990, MAX_YEAR))
        chart = df[df["Country Code"].isin(codes) & df["연도"].between(y0, y1)]
        chart = chart.pivot(index="연도", columns="표시이름", values="GDP") / 1e9
        chart.index = pd.to_datetime(chart.index.astype(str), format="%Y")  # 축에 1,990 대신 1990 표시
        st.line_chart(chart, y_label="GDP (십억 달러)", x_label="연도")

        st.subheader("2단계. 나의 관심도 점수 매기기")
        st.write("경제 점수는 자료로 자동 계산되고, 나머지는 스스로 1~5점으로 평가해요.")
        weights = st.columns(3)
        w_econ = weights[0].slider("경제 점수 비중", 0, 5, 2)
        w_me = weights[1].slider("나의 관심 점수 비중", 0, 5, 3)

        rows = []
        for code in codes:
            with st.expander(f"✏️ {names[code]} 평가하기", expanded=len(codes) <= 2):
                c1, c2, c3 = st.columns(3)
                lang = c1.slider("언어 자신감", 1, 5, 3, key=f"lang_{code}")
                culture = c2.slider("문화·생활 관심", 1, 5, 3, key=f"cul_{code}")
                job = c3.slider("하고 싶은 일과 관련", 1, 5, 3, key=f"job_{code}")
                job_name = st.text_input("그 나라에서 해 보고 싶은 직업", key=f"jobname_{code}")
            i = info[code]
            econ = (i["s_score"] + i["g_score"]) / 2
            mine = (lang + culture + job) / 3
            total = (econ * w_econ + mine * w_me) / max(w_econ + w_me, 1)
            rows.append({
                "나라": names[code],
                "경제 규모 점수": i["s_score"],
                "성장 점수": i["g_score"],
                "나의 관심 점수": round(mine, 1),
                "종합 점수(5점 만점)": round(total, 2),
                "희망 직업": job_name,
            })

        result = pd.DataFrame(rows).sort_values("종합 점수(5점 만점)", ascending=False).reset_index(drop=True)
        result.index = result.index + 1
        st.subheader("3단계. 결과")
        st.dataframe(result, width="stretch")
        best = result.iloc[0]
        st.success(f"🏆 나에게 가장 잘 맞는 나라: **{best['나라']}** (종합 {best['종합 점수(5점 만점)']}점)")

        reason = st.text_area("왜 이 나라를 골랐는지, 준비할 점은 무엇인지 적어 보세요.", key="career_reason")
        card = "[해외 진로 탐색 카드]\n\n" + result.to_string() + f"\n\n나의 생각:\n{reason}\n"
        st.download_button("📥 진로 탐색 카드 내려받기 (txt)", card, file_name="해외진로_탐색카드.txt")

# --- ② 창업 시장 크기 ---------------------------------------------------------
with tab2:
    st.subheader("1단계. 창업 아이템 정하기")
    c1, c2 = st.columns([1, 2])
    item = c1.text_input("아이템 이름", placeholder="예: 접이식 휴대용 도시락통")
    desc = c2.text_input("한 줄 설명", placeholder="예: 가볍고 세척이 쉬운 실리콘 도시락통")

    st.subheader("2단계. 시장을 좁혀 가며 크기 추정하기")
    st.caption("숫자는 정답이 아니라 '가정'이에요. 왜 그렇게 정했는지 근거를 함께 적어 보세요.")
    s1, s2, s3 = st.columns(3)
    tam_pct = s1.number_input(
        "① 이 분야가 나라 경제(GDP)에서 차지하는 비율 (%)",
        min_value=0.001, max_value=100.0, value=0.5, step=0.1, format="%.3f",
        help="예: 생활용품 시장이 GDP의 0.5%라고 가정",
    )
    sam_pct = s2.number_input(
        "② 그중 우리 아이템을 살 만한 고객 비율 (%)",
        min_value=0.1, max_value=100.0, value=10.0, step=1.0,
        help="예: 도시락을 싸 다니는 직장인·학생 비율",
    )
    som_pct = s3.number_input(
        "③ 우리가 처음에 차지할 수 있는 점유율 (%)",
        min_value=0.01, max_value=100.0, value=1.0, step=0.5,
        help="처음 시작하는 회사는 보통 아주 작게 잡아요",
    )
    basis = st.text_area("숫자를 이렇게 정한 근거", key="biz_basis")

    target_codes = codes or ["KOR"]
    if "KOR" not in target_codes:
        target_codes = ["KOR"] + target_codes  # 국내 시장과 비교

    st.subheader("3단계. 나라별 시장 크기 비교")
    rows = []
    for code in target_codes:
        gdp, year = latest_value(df, code)
        if gdp is None:
            continue
        tam = gdp * tam_pct / 100
        sam = tam * sam_pct / 100
        som = sam * som_pct / 100
        g = cagr(df, code)
        rows.append({
            "나라": names[code],
            "기준 연도": year,
            "전체 시장 TAM": fmt_usd(tam),
            "목표 시장 SAM": fmt_usd(sam),
            "우리 몫 SOM": fmt_usd(som),
            "SOM (원화)": fmt_krw(som * rate),
            "10년 성장률": f"{g:.1f}%" if g is not None else "-",
            "_som": som,
            "_som5": som * (1 + (g or 0) / 100) ** 5,
        })

    if rows:
        biz = pd.DataFrame(rows).sort_values("_som", ascending=False).reset_index(drop=True)
        biz.index = biz.index + 1
        st.dataframe(biz.drop(columns=["_som", "_som5"]), width="stretch")

        st.bar_chart(
            biz.set_index("나라")[["_som"]].rename(columns={"_som": "우리 몫 SOM (달러)"}),
            horizontal=True,
        )

        top = biz.iloc[0]
        st.success(
            f"💡 지금 기준으로 **{top['나라']}** 시장에서 기대할 수 있는 매출이 가장 커요 "
            f"(연 {top['SOM (원화)']})."
        )
        grow = biz.sort_values("_som5", ascending=False).iloc[0]
        if grow["나라"] != top["나라"]:
            st.info(
                f"📈 지금 성장 속도가 5년간 이어진다면 **{grow['나라']}** 시장이 더 커질 수도 있어요. "
                "현재 크기와 성장성 중 무엇을 더 중요하게 볼지 토론해 보세요."
            )

        st.subheader("4단계. 시장성 판단")
        choice = st.radio("어느 나라에서 먼저 시작할까요?", list(biz["나라"]), horizontal=True)
        why = st.text_area("그 나라를 고른 이유 (시장 크기, 성장성, 문화, 경쟁 등)", key="biz_why")

        card = (
            "[창업 아이템 시장성 분석 카드]\n\n"
            f"아이템: {item}\n설명: {desc}\n\n"
            f"가정: 분야 비율 {tam_pct}% → 고객 비율 {sam_pct}% → 점유율 {som_pct}%\n"
            f"근거: {basis}\n\n"
            + biz.drop(columns=["_som", "_som5"]).to_string()
            + f"\n\n첫 진출 나라: {choice}\n이유: {why}\n"
        )
        st.download_button("📥 시장성 분석 카드 내려받기 (txt)", card, file_name="창업_시장성_카드.txt")

# --- 개념 도움말 --------------------------------------------------------------
with tab3:
    st.markdown(
        """
### GDP(국내총생산)란?
한 나라 안에서 1년 동안 새로 만들어진 상품과 서비스의 가치를 모두 더한 값이에요.
나라 경제의 **크기**를 나타내요.

### 이 자료의 한계
- **명목 GDP**라서 물가 상승이 빠지지 않았어요.
- **나라 전체** 값이라 인구가 많은 나라가 커 보여요. 한 사람이 얼마나 잘사는지(1인당 GDP)와는 달라요.
- 미국 **달러**로 바꾼 값이라 환율이 변하면 숫자도 같이 변해요.

### 시장 크기 재기: TAM → SAM → SOM
| 단계 | 뜻 | 예시 (도시락통) |
|---|---|---|
| **TAM** 전체 시장 | 그 분야 전체에서 쓰이는 돈 | 그 나라의 모든 생활용품 소비 |
| **SAM** 목표 시장 | 우리 아이템이 닿을 수 있는 고객층 | 도시락을 싸 다니는 사람들 |
| **SOM** 우리 몫 | 실제로 우리가 팔 수 있는 몫 | 처음 몇 년 동안 차지할 점유율 |

### 생각해 볼 질문
1. 경제 규모가 큰 나라와 빠르게 성장하는 나라 중 어디에서 일하거나 창업하고 싶나요?
2. 숫자로 보이지 않는 요소(언어, 문화, 법과 제도, 경쟁 기업)는 무엇이 있을까요?
3. 내가 정한 비율이 너무 크거나 작지 않은지, 어떤 자료로 확인할 수 있을까요?
"""
    )
