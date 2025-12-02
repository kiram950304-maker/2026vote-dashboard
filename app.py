import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------------------------------------------
# 1. 설정 및 데이터 로드
# -----------------------------------------------------------------------------
st.set_page_config(page_title="2026 학생자치회 선거 개표 현황", layout="wide")

# [중요] 아까 복사한 '웹에 게시' CSV 링크를 아래 따옴표 안에 넣으세요.
sheet_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRnDpoyx5UV-jlLi7o8n7lklCuh9GowYXJONcfNNMcMVNsH3t4l4LOZOy7rhVuxpW5FMG4LWMNip7M2/pub?output=csv"

@st.cache_data(ttl=60) # 60초마다 데이터 자동 갱신
def load_data():
    # 헤더 없이 원본 그대로 읽어오기
    df = pd.read_csv(sheet_url, header=None)
    return df

try:
    df_raw = load_data()
except Exception as e:
    st.error(f"데이터를 불러오는데 실패했습니다. 링크를 확인해주세요. 오류: {e}")
    st.stop()

# -----------------------------------------------------------------------------
# 2. 데이터 전처리 (올려주신 엑셀 구조에 맞춰 파싱)
# -----------------------------------------------------------------------------
# 후보자 이름 가져오기 (3행에 이름이 있음 -> index 2)
# 회장 후보 (C, D, E, F 열 -> 인덱스 2, 3, 4, 5)
p_candidates = df_raw.iloc[2, 2:6].values.tolist()
# 부회장 후보 (L, M, N, O 열 -> 인덱스 11, 12, 13, 14)
vp_candidates = df_raw.iloc[2, 11:15].values.tolist()

# 실제 투표 데이터 가져오기 (5행부터 데이터 시작 -> index 4부터)
# 날짜/반 정보가 있는 행만 필터링 (A열이 비어있지 않은 행)
df_data = df_raw.iloc[4:].copy()
df_data = df_data[df_data[0].notna()] # 첫번째 열(반 정보)이 있는 것만

# --- 회장 데이터 정리 ---
df_p = df_data.iloc[:, 0:7].copy() # 반, 투표인원, 후보1~4, 기권
df_p.columns = ['반', '총원', p_candidates[0], p_candidates[1], p_candidates[2], p_candidates[3], '기권']
# 숫자로 변환 (오류 발생시 0으로 처리)
for col in df_p.columns[1:]:
    df_p[col] = pd.to_numeric(df_p[col], errors='coerce').fillna(0)

# --- 부회장 데이터 정리 ---
df_vp = df_data.iloc[:, 9:16].copy() # 반(J열=index 9) 부터
df_vp.columns = ['반', '총원', vp_candidates[0], vp_candidates[1], vp_candidates[2], vp_candidates[3], '기권']
for col in df_vp.columns[1:]:
    df_vp[col] = pd.to_numeric(df_vp[col], errors='coerce').fillna(0)

# -----------------------------------------------------------------------------
# 3. 화면 구성 (대시보드)
# -----------------------------------------------------------------------------
st.title("🏫 2026학년도 학생자치회 선거 개표 현황")
st.markdown("---")

# 탭을 나눠서 보여주기
tab1, tab2 = st.tabs(["👑 회장 선거 결과", "🎖️ 부회장 선거 결과"])

def show_results(df, candidates, title):
    # 합계 계산
    total_votes = df[candidates].sum().sort_values(ascending=False)
    
    # 1. 상단 지표 (당선 유력 후보 및 총 투표수)
    winner = total_votes.index[0]
    col1, col2, col3 = st.columns(3)
    col1.metric("총 투표수", f"{int(df['총원'].sum())}명")
    col2.metric("현재 1위", winner)
    col3.metric("개표 진행률", "실시간 집계 중")

    # 2. 차트 그리기
    col_chart1, col_chart2 = st.columns([2, 1])
    
    with col_chart1:
        st.subheader(f"📊 {title} 득표 현황")
        fig_bar = px.bar(
            x=total_votes.index, 
            y=total_votes.values, 
            color=total_votes.index,
            text=total_votes.values,
            labels={'x': '후보', 'y': '득표수'},
        )
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_chart2:
        st.subheader("득표 비율")
        fig_pie = px.pie(
            names=total_votes.index, 
            values=total_votes.values,
            hole=0.4
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    # 3. 상세 표 보여주기 (옵션)
    with st.expander("반별 상세 득표 결과 보기"):
        st.dataframe(df)

with tab1:
    show_results(df_p, p_candidates, "회장")

with tab2:
    show_results(df_vp, vp_candidates, "부회장")

# 새로고침 버튼
if st.button('데이터 새로고침'):
    st.rerun()
