import calendar
import os
import ssl
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# [병합 안내] 팀원들과 하나의 .py 파일로 합칠 경우, 아래 st.set_page_config() 줄은 삭제하거나 주석(#) 처리해 주세요.
st.set_page_config(page_title="생일 통계 분석", page_icon="🎂", layout="wide")


@st.cache_data
def load_data():
    csv_path = "data/us_births_1994_2014.csv"
    if not os.path.exists(csv_path):
        with st.spinner("출생 통계 데이터를 처음 불러오는 중입니다..."):
            ssl._create_default_https_context = ssl._create_unverified_context
            os.makedirs("data", exist_ok=True)
            url_cdc = "https://raw.githubusercontent.com/fivethirtyeight/data/master/births/US_births_1994-2003_CDC_NCHS.csv"
            url_ssa = "https://raw.githubusercontent.com/fivethirtyeight/data/master/births/US_births_2000-2014_SSA.csv"
            df_cdc = pd.read_csv(url_cdc)
            df_ssa = pd.read_csv(url_ssa)
            df_total = pd.concat([df_cdc[df_cdc["year"] < 2000], df_ssa], ignore_index=True)
            df_total.to_csv(csv_path, index=False)
    return pd.read_csv(csv_path)


df = load_data()
years = sorted(df["year"].unique())

# --- 제목 ---
st.title("🎂 생일 통계 분석 (Birth Statistics)")
st.caption("※ 개인정보(이름·학번 등)는 수집하지 않으며, 공개 통계 데이터만 활용합니다.")

# --- 1. 생년월일 입력 창 (메인 화면 최상단 배치) ---
# 앞 페이지에서 st.session_state에 birth_year, birth_month, birth_day를 저장해 넘겨주면 자동으로 이어받습니다.
default_year = st.session_state.get("birth_year", 2005 if 2005 in years else years[0])
default_month = st.session_state.get("birth_month", 8)
default_day = st.session_state.get("birth_day", 15)

with st.container(border=True):
    st.subheader("📅 생년월일 입력")
    st.markdown("분석할 생년월일을 먼저 선택해 주세요.")
    in_col1, in_col2, in_col3 = st.columns(3)

    with in_col1:
        selected_year = st.selectbox(
            "출생 연도",
            years,
            index=years.index(default_year) if default_year in years else 0,
            format_func=lambda x: f"{x}년",
        )
    with in_col2:
        selected_month = st.selectbox(
            "출생 월",
            list(range(1, 13)),
            index=default_month - 1,
            format_func=lambda x: f"{x}월",
        )
    with in_col3:
        # 선택한 연·월에 맞는 최대 일수 계산 (윤년 2월 29일 자동 반영)
        max_day = calendar.monthrange(selected_year, selected_month)[1]
        selected_day = st.selectbox(
            "출생 일",
            list(range(1, max_day + 1)),
            index=min(default_day - 1, max_day - 1),
            format_func=lambda x: f"{x}일",
        )

# 선택한 값을 session_state에 저장 (다른 팀원 페이지와 데이터 공유용)
st.session_state["birth_year"] = selected_year
st.session_state["birth_month"] = selected_month
st.session_state["birth_day"] = selected_day

st.divider()

# --- 2. 데이터 집계 및 순위 계산 ---
# 1) 연도별 출생 분포 (1994~2014)
yearly_df = df.groupby("year", as_index=False)["births"].sum()
yearly_df["rank"] = yearly_df["births"].rank(ascending=False, method="min").astype(int)
my_year_row = yearly_df[yearly_df["year"] == selected_year].iloc[0]
my_year_births = int(my_year_row["births"])
my_year_rank = int(my_year_row["rank"])

# 2) 내가 태어난 해의 월별 출생 분포 (1~12월)
year_filtered = df[df["year"] == selected_year]
monthly_df = year_filtered.groupby("month", as_index=False)["births"].sum()
monthly_df["share"] = monthly_df["births"] / monthly_df["births"].sum() * 100
monthly_df["rank"] = monthly_df["births"].rank(ascending=False, method="min").astype(int)
my_month_row = monthly_df[monthly_df["month"] == selected_month].iloc[0]
my_month_births = int(my_month_row["births"])
my_month_share = my_month_row["share"]
my_month_rank = int(my_month_row["rank"])

# 3) 366일 일별 출생 빈도 및 희귀도 순위 (출생아 수가 적을수록 희귀도 1위)
daily_df = df.groupby(["month", "date_of_month"], as_index=False)["births"].sum()
daily_df["rarity_rank"] = daily_df["births"].rank(ascending=True, method="min").astype(int)
my_day_row = daily_df[(daily_df["month"] == selected_month) & (daily_df["date_of_month"] == selected_day)].iloc[0]
my_rarity_rank = int(my_day_row["rarity_rank"])

# --- 3. 상단 요약 카드 3개 ---
st.subheader(f"📊 {selected_year}년 {selected_month}월 {selected_day}일 출생 통계 요약")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label=f"{selected_year}년 전체 출생아 수",
        value=f"{my_year_births:,}명",
        delta=f"전체 21개년 중 {my_year_rank}위",
        delta_color="off",
    )
with col2:
    st.metric(
        label=f"{selected_year}년 {selected_month}월 출생아 수",
        value=f"{my_month_births:,}명",
        delta=f"해당 연도 비중 {my_month_share:.1f}% (12개월 중 {my_month_rank}위)",
        delta_color="off",
    )
with col3:
    st.metric(
        label=f"{selected_month}월 {selected_day}일 생일 희귀도 순위",
        value=f"{my_rarity_rank}위 / 366일",
        delta="1위에 가까울수록 희귀한 생일",
        delta_color="off",
    )

st.divider()

# --- 4. 중단 좌·우 막대그래프 2개 ---
chart_left, chart_right = st.columns(2)

with chart_left:
    st.subheader("1. 연도별 출생 분포 (1994~2014년)")
    year_colors = ["#FF5A36" if y == selected_year else "#CBD5E1" for y in yearly_df["year"]]
    fig_year = go.Figure(
        data=[
            go.Bar(
                x=yearly_df["year"].astype(str) + "년",
                y=yearly_df["births"],
                marker_color=year_colors,
                hovertemplate="%{x}<br>출생아 수: %{y:,}명<extra></extra>",
            )
        ]
    )
    fig_year.update_layout(
        height=340,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title="출생 연도",
        yaxis_title="출생아 수 (명)",
        plot_bgcolor="white",
    )
    st.plotly_chart(fig_year, use_container_width=True)

with chart_right:
    st.subheader(f"2. 내가 태어난 해의 월별 출생 분포 ({selected_year}년)")
    month_colors = ["#FF5A36" if m == selected_month else "#CBD5E1" for m in monthly_df["month"]]
    fig_month = go.Figure(
        data=[
            go.Bar(
                x=monthly_df["month"].astype(str) + "월",
                y=monthly_df["births"],
                marker_color=month_colors,
                customdata=monthly_df["share"],
                hovertemplate="%{x}<br>출생아 수: %{y:,}명 (비중 %{customdata:.1f}%)<extra></extra>",
            )
        ]
    )
    fig_month.update_layout(
        height=340,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title="출생 월",
        yaxis_title="출생아 수 (명)",
        plot_bgcolor="white",
    )
    st.plotly_chart(fig_month, use_container_width=True)

# --- 5. 하단 366일 달력 히트맵 ---
st.subheader("3. 연간(366일) 일별 출생 빈도 및 희귀도 순위 히트맵")
st.caption("색이 진할수록 흔한 생일, 연할수록 희귀한 생일입니다. 마우스를 올리면 희귀도 순위를 확인할 수 있습니다. (× 표시는 달력에 없는 날짜)")

z_matrix = np.full((12, 31), np.nan)
hover_matrix = np.empty((12, 31), dtype=object)
invalid_dates = []

for m in range(1, 13):
    for d in range(1, 32):
        row = daily_df[(daily_df["month"] == m) & (daily_df["date_of_month"] == d)]
        if not row.empty:
            b_val = int(row["births"].iloc[0])
            r_val = int(row["rarity_rank"].iloc[0])
            z_matrix[m - 1, d - 1] = b_val
            hover_matrix[m - 1, d - 1] = f"{m}월 {d}일<br>희귀도 순위: {r_val}위 / 366일<br>누적 출생아 수: {b_val:,}명"
        else:
            hover_matrix[m - 1, d - 1] = ""
            invalid_dates.append((m - 1, d - 1))

fig_heat = go.Figure(
    data=go.Heatmap(
        z=z_matrix,
        x=[f"{d}일" for d in range(1, 32)],
        y=[f"{m}월" for m in range(1, 13)],
        colorscale="Blues",
        hoverongaps=False,
        customdata=hover_matrix,
        hovertemplate="%{customdata}<extra></extra>",
        colorbar=dict(title="출생 빈도"),
    )
)

# 달력에 존재하지 않는 날짜(2월 30·31일, 4·6·9·11월 31일)에 연회색 배경과 '×' 표시
for r_idx, c_idx in invalid_dates:
    fig_heat.add_shape(
        type="rect",
        x0=c_idx - 0.5,
        x1=c_idx + 0.5,
        y0=r_idx - 0.5,
        y1=r_idx + 0.5,
        fillcolor="#F1F5F9",
        line=dict(color="#E2E8F0", width=1),
    )
    fig_heat.add_annotation(
        x=c_idx,
        y=r_idx,
        text="×",
        showarrow=False,
        font=dict(color="#94A3B8", size=14),
    )

# 선택한 내 생일 칸에 빨간 테두리와 별(★) 표시
sel_col = selected_day - 1
sel_row = selected_month - 1
fig_heat.add_shape(
    type="rect",
    x0=sel_col - 0.5,
    x1=sel_col + 0.5,
    y0=sel_row - 0.5,
    y1=sel_row + 0.5,
    line=dict(color="#FF2E00", width=3),
)
fig_heat.add_annotation(
    x=sel_col,
    y=sel_row,
    text="★",
    showarrow=False,
    font=dict(color="#FF2E00", size=14),
)

fig_heat.update_layout(
    height=430,
    margin=dict(l=20, r=20, t=20, b=20),
    xaxis=dict(side="top", dtick=1),
    yaxis=dict(autorange="reversed", dtick=1),
    plot_bgcolor="white",
)
st.plotly_chart(fig_heat, use_container_width=True)

# --- 6. 정직한 분석 및 데이터 한계 안내 ---
st.info(
    "📌 **데이터 출처 및 분석 유의사항**\n"
    "- 국내 공공데이터(통계청)는 개인정보 보호 정책상 일별 출생 통계를 비공개하므로, 본 페이지는 미국 질병통제예방센터(CDC) 및 사회보장국(SSA)의 1994~2014년 공개 일별 출생 데이터를 기반으로 구성되었습니다.\n"
    "- **2월 29일**은 4년에 한 번 돌아오는 윤일이므로 전체 누적 표본 수 자체가 적어 희귀도 1위로 집계됩니다."
)