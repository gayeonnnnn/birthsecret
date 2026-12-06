import streamlit as st

# 1. 앱 전체 기본 설정
st.set_page_config(
    page_title="출생의 비밀",
    page_icon="🎂",
    layout="wide",
)

# 2. 팀원들 원본 파일 안의 설정 코드와 충돌하지 않도록 자동 방지
st.set_page_config = lambda *args, **kwargs: None

# 3. 4개의 원본 파일을 순서대로 연결 (원본 수정 없음)
pages = [
    st.Page("main.py", title="메인 페이지", icon="🎂", default=True),
    st.Page("page1.py", title="나의 운세", icon="🔮"),
    st.Page("2_events.py", title="내 생일에는 어떤 일이?", icon="📜"),
    st.Page("birth_stats_final.py", title="동갑내기 출생 통계", icon="📊"),
]

# 4. 왼쪽 사이드바 메뉴 실행
pg = st.navigation(pages)
pg.run()