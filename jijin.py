import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

# 페이지 설정
st.set_page_config(page_title="세계 지진 위험도 예측", layout="wide")

# 1. 데이터 로드 (캐싱을 사용하여 속도 향상)
@st.cache_data
def load_data():
    return pd.read_pickle('jijin.pkl')

df_new = load_data()

# 군집별 위험도 및 색상 매핑
risk_dict = {0: '높음', 1: '낮음', 2: '중간'}
colors = {0: 'red', 1: 'blue', 2: 'green'}

# --- 세션 상태 초기화 ---
if 'button_clicked' not in st.session_state:
    st.session_state.button_clicked = False

# 2. 메인 화면 UI 구성
st.title("🌍 세계 지진 데이터 분석 및 예측")
st.markdown("특정 위치의 위도와 경도를 입력하면, 주변 5도 이내의 과거 지진 데이터를 분석하여 **예상 위험도**를 알려줍니다.")

# 3. 사용자 입력 받기
col1, col2 = st.columns(2)
with col1:
    lat = st.number_input("위도 입력 (Latitude)", value=36.0, format="%.4f")
with col2:
    lon = st.number_input("경도 입력 (Longitude)", value=128.0, format="%.4f")

# 4. 버튼 클릭 이벤트 처리
if st.button("위험도 예측하기", type="primary"):
    # 버튼이 클릭되면 세션 상태를 True로 변경
    st.session_state.button_clicked = True

# 5. 예측 및 시각화 실행 (버튼이 클릭된 상태라면 계속 유지)
if st.session_state.button_clicked:
    # 입력한 위/경도 주변 5도 이내 데이터 필터링
    near_df = df_new[(df_new['위도'] >= lat - 5) & (df_new['위도'] <= lat + 5) & 
                     (df_new['경도'] >= lon - 5) & (df_new['경도'] <= lon + 5)]
    
    if near_df.empty:
        st.warning(f"입력하신 위도 {lat}, 경도 {lon} 주변 5도 이내에는 지진 데이터가 없습니다. 예측이 불가능합니다.")
    else:
        # 주변 군집의 비율 계산 및 가장 많은 군집 찾기
        cluster_ratio = near_df['cluster'].value_counts(normalize=True)
        main_cluster = cluster_ratio.idxmax()
        risk_level = risk_dict[main_cluster]
        
        # 결과 출력
        st.success(f"### 🚨 예측된 위험도: **{risk_level}**")
        st.info(f"주변 5도 이내에서 총 {len(near_df)}건의 지진 데이터를 분석한 결과입니다.")
        
        # 6. 지도에 시각화
        m = folium.Map(location=[lat, lon], zoom_start=5)
        
        # 주변 지진 데이터 마커 표시
        for i in range(len(near_df)):
            cluster = near_df.iloc[i]['cluster']
            folium.CircleMarker(
                location=[near_df.iloc[i]['위도'], near_df.iloc[i]['경도']],
                radius=3,
                color=colors[cluster],
                fill=True,
                fill_color=colors[cluster],
                tooltip=f"규모: {near_df.iloc[i]['규모']} / 깊이: {near_df.iloc[i]['진원깊이']}"
            ).add_to(m)
            
        # 사용자가 입력한 예측 위치 표시 (검은색 별)
        folium.Marker(
            location=[lat, lon],
            icon=folium.Icon(color='black', icon='star'),
            tooltip="예측 위치"
        ).add_to(m)
        
        # Streamlit에 Folium 지도 출력
        # 지도를 조작해도 화면이 다시 그려질 때 결과를 유지하도록 설정
        st_folium(m, width=800, height=500, returned_objects=[])