
import streamlit as st

# 1. 페이지 기본 설정 (가장 안정적인 멀티페이지 기본 구조)
st.set_page_config(
    page_title="출생의 비밀",
    page_icon="🎂",
    layout="wide",
)

# 2. 상단 메인 배너 (앱 이름, 한 줄 소개, 목표)
st.title("🎂 출생의 비밀")
st.subheader("자신의 생일과 관련된 사실들을 재미있게 확인할 수 있는 앱입니다.")

st.info(
    "🎯 **앱의 목표**  \n"
    "생일을 맞았거나 자신의 생일에 대해 궁금한 사람들이 **오늘의 운세**부터 "
    "**내가 태어난 날에 일어난 역사적 사건**, **동갑내기 출생 통계**까지 "
    "한눈에 재밌게 확인하기 위해 이 앱을 사용합니다."
)

st.divider()

# 3. 페이지 안내 (팀원별 기능 소개 카드)
st.subheader("🗂️ 페이지 안내")
st.caption("왼쪽 사이드바 메뉴에서 각 팀원이 만든 상세 페이지로 이동할 수 있습니다.")

p1, p2, p3 = st.columns(3)
with p1:
    with st.container(border=True):
        st.markdown("### 🔮 나의 운세")
        st.write("생년월일을 바탕으로 오늘의 생일 운세와 행운의 포인트를 확인합니다.")
        st.caption("담당: 박태성 (국제학부)")

with p2:
    with st.container(border=True):
        st.markdown("### 📜 내 생일에는 어떤 일이?")
        st.write("내가 태어난 날에 실제로 일어났던 흥미로운 역사적 사건을 조회합니다.")
        st.caption("담당: 정윤서 (한문학과)")

with p3:
    with st.container(border=True):
        st.markdown("### 📊 동갑내기 출생 통계")
        st.write("나와 같은 해에 태어난 동갑내기들의 출생아 수와 통계 데이터를 보여줍니다.")
        st.caption("담당: 박종혁 (교육학과)")

st.divider()

# 4. 팀원 소개 & 데이터 출처
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("👥 팀원 소개")
    team_data = [
        {"역할": "팀장", "이름": "김가연", "학과": "국어국문학과", "담당 페이지": "메인 페이지"},
        {"역할": "팀원", "이름": "박태성", "학과": "국제학부", "담당 페이지": "나의 운세"},
        {"역할": "팀원", "이름": "정윤서", "학과": "한문학과", "담당 페이지": "내 생일에는 어떤 일이 일어났을까?"},
        {"역할": "팀원", "이름": "박종혁", "학과": "교육학과", "담당 페이지": "동갑내기 출생 통계"},
    ]
    st.dataframe(team_data, use_container_width=True, hide_index=True)

with right_col:
    st.subheader("📚 데이터 출처")
    st.markdown(
        """
        - **동갑내기 출생 통계:** 미국 질병통제예방센터(CDC) 및 사회보장국(SSA)
        - **역사적 사건 데이터:** 위키백과 / 역사 날짜별 사건 기록 데이터
        - **운세 알고리즘:** 생년월일 기반 자체 제작 운세 로직
    
        """
    )
