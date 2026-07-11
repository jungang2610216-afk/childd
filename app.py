import streamlit as st
import os
import base64
import plotly.graph_objects as go
import numpy as np

# 🎨 1. 지정 컬러 팔레트 기반 UI 스타일링
st.set_page_config(page_title="주변 환경 분석 기반 AI 밤길 안심 길찾기", layout="centered")
st.markdown("""
<style>
.stApp {
    max-width: 430px;
    margin: 0 auto;
    border: 4px solid #2F5A96;
    padding: 15px;
    border-radius: 40px;
    background-color: #FFFFFF;
    font-family: 'Malgun Gothic', sans-serif;
}
.main-header {
    background-color: #77A8ED;
    color: white;
    padding: 10px;
    border-radius: 12px;
    text-align: center;
    font-weight: bold;
    margin-bottom: 10px;
}
.ai-guide-box {
    background-color: #F4FAF7;
    padding: 12px;
    border-radius: 10px;
    font-size: 12px;
    line-height: 1.6;
    border-left: 4px solid #7ECCA9;
    margin: 8px 0;
    color: #2F5A96;
    font-weight: bold;
    white-space: pre-wrap;
}
.route-title { font-size: 15px; font-weight: bold; color: #2F5A96; }
.route-meta { font-size: 13px; color: #64748B; margin-bottom: 5px; }
.widget-container { display: flex; justify-content: space-between; gap: 8px; margin-top: 12px; }
.widget-box {
    flex: 1;
    border: 1px solid #77A8ED;
    border-radius: 12px;
    padding: 10px;
    text-align: center;
    background-color: #F7EFB7;
}
.widget-lbl { font-size: 11px; color: #2F5A96; font-weight: bold; margin-bottom: 2px; }
.widget-val { font-size: 14px; font-weight: bold; color: #2F5A96; }
.menu-item {
    display: flex;
    justify-content: space-between;
    padding: 14px 8px;
    border-bottom: 1px solid #E2E8F0;
    font-size: 14px;
    color: #2F5A96;
    font-weight: bold;
}
.stButton>button {
    border-radius: 12px !important;
}
div[data-testid="stPopover"] > button {
    border: none !important;
    background: transparent !important;
    font-size: 20px !important;
    color: #2F5A96 !important;
    padding: 0px 5px !important;
}
</style>
""", unsafe_allow_html=True)
    
# 🔄 2. 세션 상태 초기화
if "page" not in st.session_state: st.session_state.page = "home"
if "start_point" not in st.session_state: st.session_state.start_point = ""
if "end_point" not in st.session_state: st.session_state.end_point = ""
if "search_query" not in st.session_state: st.session_state.search_query = ""
    
if "show_light" not in st.session_state: st.session_state.show_light = False
if "show_cctv" not in st.session_state: st.session_state.show_cctv = False
if "current_route" not in st.session_state: st.session_state.current_route = "route_3"
if "location_sharing" not in st.session_state: st.session_state.location_sharing = True
    
# =========================================================================
# 📊 3. 중앙 집중식 인프라 데이터 마스터셋 (정상 복구 완료)
# =========================================================================
schools = [
    {"pos": [72.2, 47.3], "lbl": "제주제일중학교"},
    {"pos": [79.6, 36.2], "lbl": "남광초등학교"},
    {"pos": [80.1, 13.0], "lbl": "제주중앙여자고등학교"}
]
    
stores = [
    [38.0, 55.5], [69.5, 70.5], [59.5, 25.5], [48.0, 45.0],
    [19.5, 63.0], [39.5, 73.0], [84.5, 18.0], [61.8, 52.0], [45.5, 81.0]
]
    
lights = [
    [17.3, 24.2], [18.5, 27.6], [19.8, 31.0], [21.2, 34.4], [22.8, 38.6],
    [24.5, 42.8], [26.1, 47.0], [28.8, 54.0], [30.4, 58.2], [32.0, 62.4],
    [33.6, 66.6], [35.3, 70.8], [36.9, 75.0], [38.5, 79.2], [40.1, 83.4],
    [41.5, 87.0], [42.9, 90.6], [44.3, 94.2], [45.7, 97.8], [47.0, 99.5],
    [42.2, 91.5], [44.7, 86.0], [47.5, 80.5], [52.1, 88.5], [54.3, 83.1],
    [56.8, 91.5], [63.2, 91.5], [69.5, 75.0], [29.8, 64.5], [43.5, 57.5],
    [52.5, 56.5], [54.5, 62.0], [53.2, 51.2], [54.8, 45.4], [50.5, 39.5],
    [64.2, 61.5], [68.5, 55.0], [74.0, 68.5], [77.5, 54.8], [71.5, 42.6],
    [74.5, 37.0], [78.5, 37.0], [80.5, 47.5], [84.5, 42.6], [83.0, 31.5],
    [86.5, 36.5], [56.5, 32.0], [58.5, 22.0], [61.0, 26.5], [64.5, 19.5],
    [68.5, 14.5], [71.5, 24.5], [74.5, 19.5], [79.5, 14.5], [79.5, 19.5],
    [84.0, 14.5], [87.5, 8.5]
]
    
cctv_configs = [
    {"pos": [37.0, 75.0], "ang": [180, 270]},
    {"pos": [51.0, 58.0], "ang": [90, 180]},
    {"pos": [65.0, 50.0], "ang": [270, 360]},
    {"pos": [59.0, 24.0], "ang": [0, 90]},
    {"pos": [75.0, 17.0], "ang": [180, 270]},
    {"pos": [54.0, 11.0], "ang": [90, 180]},
    {"pos": [50.0, 80.0], "ang": [180, 270]},
    {"pos": [68.0, 80.0], "ang": [0, 90]},
    {"pos": [28.0, 50.0], "ang": [90, 180]},
    {"pos": [49.0, 35.0], "ang": [270, 360]}
]

# =========================================================================
# 🗺️ 대화형 지도 렌더링 함수 (그려두신 지도 + 필수 마커들 오버레이)
# =========================================================================
def render_interactive_map():
    fig = go.Figure()
        
    current_bg = "지도.png"
    if st.session_state.page == "route":
        if st.session_state.current_route == "route_1":
            current_bg = "살안.png"
        elif st.session_state.current_route == "route_2":
            current_bg = "완안.png"
        elif st.session_state.current_route == "route_3":
            current_bg = "안 안전.png"
        
    if os.path.exists(current_bg):
        with open(current_bg, "rb") as f:
            encoded_image = base64.b64encode(f.read()).decode()
        fig.add_layout_image(
            dict(
                source=f"data:image/png;base64,{encoded_image}",
                xref="x", yref="y", x=0, y=100, sizex=100, sizey=100,
                sizing="stretch", opacity=1.0, layer="below"
            )
        )
    else:
        fig.add_annotation(text=f"📂 폴더 내에 '{current_bg}' 파일이 필요합니다.", x=50, y=50, showarrow=False)
        
    # 🏫 학교 위치 매핑
    for s in schools:
        fig.add_trace(go.Scatter(
            x=[s["pos"][0]], y=[s["pos"][1]], mode="text",
            text="🏫", textfont=dict(size=18),
            hoverinfo="text", hovertext=s["lbl"], showlegend=False
        ))
        
    # 🏪 편의점 위치 매핑 복구 완료
    for s in stores:
        fig.add_trace(go.Scatter(
            x=[s[0]], y=[s[1]], mode="text",
            text="🏪", textfont=dict(size=14),
            hoverinfo="skip", showlegend=False
        ))
        
    # 💡 가로등 토글 레이어
    if st.session_state.show_light:
        fig.add_trace(go.Scatter(
            x=[l[0] for l in lights], y=[l[1] for l in lights], mode="markers",
            marker=dict(size=25, color="rgba(247, 239, 183, 0.45)", line=dict(width=0)),
            showlegend=False, hoverinfo="skip"
        ))
        fig.add_trace(go.Scatter(
            x=[l[0] for l in lights], y=[l[1] for l in lights], mode="text",
            text="💡", textfont=dict(size=9),
            showlegend=False, hoverinfo="skip"
        ))
        
    # 🎥 CCTV 토글 레이어
    if st.session_state.show_cctv:
        for cc in cctv_configs:
            steps = 20
            angles = np.linspace(np.radians(cc["ang"][0]), np.radians(cc["ang"][1]), steps)
            r = 8
            wx = [cc["pos"][0]] + (cc["pos"][0] + r * np.cos(angles)).tolist() + [cc["pos"][0]]
            wy = [cc["pos"][1]] + (cc["pos"][1] + r * np.sin(angles)).tolist() + [cc["pos"][1]]
            fig.add_trace(go.Scatter(
                x=wx, y=wy, fill="toself",
                fillcolor="rgba(128, 128, 128, 0.4)", line=dict(width=0),
                showlegend=False, hoverinfo="skip"
            ))
            fig.add_trace(go.Scatter(
                x=[cc["pos"][0]], y=[cc["pos"][1]], mode="markers+text",
                marker=dict(size=0), text="🎥", textfont=dict(size=12),
                showlegend=False, hoverinfo="skip"
            ))
        
    fig.update_xaxes(visible=False, range=[0, 100], showgrid=False, zeroline=False, fixedrange=True)
    fig.update_yaxes(visible=False, range=[0, 100], showgrid=False, zeroline=False, scaleanchor="x", scaleratio=1, fixedrange=True)
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0), height=380,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", dragmode=False
    )
    st.plotly_chart(fig, use_container_width=True, config={'scrollZoom': False, 'displayModeBar': False})
    
    
# ==========================================
# 📱 [화면 1] 처음 홈 화면
# ==========================================
if st.session_state.page == "home":
    st.markdown('<div class="main-header">✨ 주변 환경 분석 기반 AI 밤길 안심 길찾기</div>', unsafe_allow_html=True)
    st.info("이 서비스는 범죄를 예측하지 않습니다. 길의 환경 요소(조명, 자연적 감시, 활동성 등)를 바탕으로 야간 보행자가 얼마나 안심하고 걸을 수 있는지를 AI가 평가합니다. (CPTED 기반)", icon="ℹ️")
    
    col_p, col_s, col_m = st.columns([1, 4, 1])
    with col_p:
        if st.button("👤", key="h_prof"): st.session_state.page = "profile"; st.rerun()
    with col_s:
        search_val = st.text_input("", placeholder="🔍 주소 또는 '우리집'을 입력하세요", key="h_search", label_visibility="collapsed")
        if search_val: st.session_state.search_query = search_val
    with col_m: st.button("🎙️", key="h_mic")
    
    render_interactive_map()
        
    c_btn1, c_btn2 = st.columns(2)
    with c_btn1:
        lbl_l = "💡 가로등 레이어 해제" if st.session_state.show_light else "💡 가로등 인프라 확인"
        if st.button(lbl_l, use_container_width=True, key="h_light_toggle"):
            st.session_state.show_light = not st.session_state.show_light
            st.session_state.show_cctv = False
            st.rerun()
    with c_btn2:
        lbl = "🎥 CCTV 레이어 해제" if st.session_state.show_cctv else "🎥 CCTV 인프라 확인"
        if st.button(lbl, use_container_width=True, key="h_cctv_toggle"):
            st.session_state.show_cctv = not st.session_state.show_cctv
            st.session_state.show_light = False
            st.rerun()
        
    if st.session_state.search_query:
        st.write("")
        st.info(f"📍 검색된 위치: **{st.session_state.search_query}**")
        col_st, col_en = st.columns(2)
        with col_st:
            if st.button("🔵 출발지로 설정", use_container_width=True, key="h_start_btn"):
                st.session_state.start_point = st.session_state.search_query
                st.session_state.search_query = ""
                st.rerun()
        with col_en:
            if st.button("🔴 도착지로 설정", use_container_width=True, key="h_end_btn"):
                st.session_state.end_point = st.session_state.search_query
                st.session_state.search_query = ""
                st.rerun()
        
    if st.session_state.start_point and st.session_state.end_point:
        st.markdown(f"📌 **출발:** `{st.session_state.start_point}` ｜ **도착:** `{st.session_state.end_point}`")
        if st.button("🛣️ 맞춤형 안심 귀가 경로 탐색", use_container_width=True, key="h_find_btn"):
            st.session_state.page = "route"; st.rerun()
        
    st.write("---")
    if st.button("⭐ 단축 탐색: 우리집 안심 귀가 코스", use_container_width=True, key="h_quick_home"):
        st.session_state.start_point = "제주중앙여자고등학교"
        st.session_state.end_point = "우리집"
        st.session_state.page = "route"
        st.rerun()
        
    st.markdown("""
    <div class="widget-container">
    <div class="widget-box"><div class="widget-lbl">현재 날씨</div><div class="widget-val">☁️ 19°C</div></div>
    <div class="widget-box"><div class="widget-lbl">현재 미세먼지</div><div class="widget-val" style="color:#2F5A96;">🟢 좋음 6</div></div>
    </div>
    """, unsafe_allow_html=True)
        
        
# ==========================================
# 👤 [화면 2] 프로필 화면
# ==========================================
elif st.session_state.page == "profile":
    if st.button("⬅️ 메인화면으로 돌아가기", key="p_back"): st.session_state.page = "home"; st.rerun()
    st.write("")
    st.markdown("""
    <div style="text-align: center; margin-top: 10px;">
    <div style="width: 100px; height: 100px; background-color: #D9D9D9; border-radius: 50%; margin: 0 auto; display: flex; align-items: center; justify-content: center;">
    <span style="font-size: 55px; color: white;">🧒</span>
    </div>
    <div style="font-size: 16px; font-weight: bold; margin-top: 12px; color: #000000;">자녀 (보호자 연동됨)</div>
    <div style="font-size: 13px; color: #718096; margin-top: 2px;">child_demo</div>
    <hr style="border: 0; border-top: 1px solid #CBD5E1; margin: 15px 0 10px 0;">
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div style="font-size: 15px; font-weight: bold; color: #000000; margin-bottom: 8px;">연동된 보호자</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 15px;">
    <div style="width: 48px; height: 48px; background-color: #77A8ED; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px;">👤</div>
    <div style="font-size: 14px; color: #2F5A96; font-weight: bold;">엄마/아빠 (실시간 관제 활성)</div>
    </div>
    <hr style="border: 0; border-top: 1px solid #CBD5E1; margin: 15px 0 5px 0;">
    """, unsafe_allow_html=True)
    
    col_lbl, col_btn = st.columns([3, 1])
    with col_lbl:
        status_text = "허용" if st.session_state.location_sharing else "비허용"
        status_color = "#48BB78" if st.session_state.location_sharing else "#E53E3E"
        st.markdown(f'<div style="font-size: 14px; font-weight: bold; color: #000000; padding-top: 12px;">위치 실시간 공유 <span style="color: {status_color}; font-size: 12px; font-weight: bold;">({status_text})</span></div>', unsafe_allow_html=True)
    with col_btn:
        st.markdown('<div style="padding-top: 5px;"></div>', unsafe_allow_html=True)
        is_active = st.toggle("", value=st.session_state.location_sharing, key="toggle_location", label_visibility="collapsed")
        if is_active != st.session_state.location_sharing:
            st.session_state.location_sharing = is_active
            st.rerun()
    st.markdown('<div style="border-bottom: 1px solid #E2E8F0; margin-top: -5px; margin-bottom: 5px;"></div>', unsafe_allow_html=True)
        
    st.markdown("""
    <div class="menu-item" style="color: #000000; font-weight: bold; font-size: 14px; padding: 12px 4px;"><span>안심 귀가 구역 설정</span></div>
    <div class="menu-item" style="color: #000000; font-weight: bold; font-size: 14px; padding: 12px 4px;"><span>SOS 긴급 신고 관리</span></div>
    <div style="height: 35px;"></div>
    """, unsafe_allow_html=True)
        
        
# ==========================================
# 🛣️ [화면 3] 경로 결과 안내 화면
# ==========================================
elif st.session_state.page == "route":
    st.markdown('<div class="main-header">✨ 주변 환경 분석 기반 AI 밤길 안심 길찾기</div>', unsafe_allow_html=True)
    st.info("이 서비스는 범죄를 예측하지 않습니다. 길의 환경 요소(조명, 자연적 감시, 활동성 등)를 바탕으로 야간 보행자가 얼마나 안심하고 걸을 수 있는지를 AI가 평가합니다. (CPTED 기반)", icon="ℹ️")
    
    col_p, col_s, col_m = st.columns([1, 4, 1])
    with col_p:
        if st.button("👤", key="r_prof"): st.session_state.page = "profile"; st.rerun()
    with col_s:
        st.text_input("", value=f"🔴 목적지: {st.session_state.end_point}", disabled=True, label_visibility="collapsed", key="r_dest_disp")
    with col_m: st.button("🎙️", key="r_mic")
    st.caption(f"🔵 출발지: {st.session_state.start_point}")
    render_interactive_map()
    st.write("---")
        
    total_l = 47
    total_c = 10
    total_s = len(stores)
        
    routes_info = [
        {
            "id": "route_1",
            "name": "🥈 균형 안심 경로",
            "meta": "⏱️ 10분 걸음 | 🏃 1,200 걸음",
            "score": "평균 안전도: 82.4점",
            "guide": f"🤖 [AI 안내]\n지도에 표시된 {total_l}개의 가로등과 {total_c}개의 CCTV 밀도를 고르게 반영하여 안전성과 소요 시간이 절충되었습니다.",
            "density": {"light": 0.65, "cctv": 0.70, "store": 0.85}
        },
        {
            "id": "route_2",
            "name": "🥉 최단 일반 경로",
            "meta": "⏱️ 16분 걸음 | 🏃 1,800 걸음",
            "score": "평균 안전도: 73.1점",
            "guide": f"🤖 [AI 안내]\n선 길이 1260m 기준의 코스입니다. 안전 가로등 인프라 밀도는 다른 선택지에 비해 낮지만 최적 동선을 지원합니다.",
            "density": {"light": 0.35, "cctv": 0.40, "store": 0.25}
        },
        {
            "id": "route_3",
            "name": "🥇 최적 안심 경로",
            "meta": "⏱️ 6분 걸음 | 🏃 743 걸음",
            "score": "평균 안전도: 91.2점 (강력 추천)",
            "guide": f"🤖 [AI 안내]\n지도 상 가장 직관적인 520m 전방 최적 선 길이를 가집니다. 24시 편의점 대피 거점 및 큰길 위주라 밤길 가시성이 뛰어납니다.",
            "density": {"light": 0.95, "cctv": 0.88, "store": 0.60}
        }
    ]
        
    for r in routes_info:
        col_title_area, col_menu_area = st.columns([8.5, 1.5])
        with col_title_area:
            st.markdown(f'<div class="route-title">{r["name"]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="route-meta">{r["meta"]} ｜ {r["score"]}</div>', unsafe_allow_html=True)
        with col_menu_area:
            with st.popover("⋮"):
                st.caption("📊 상세 인프라 밀도 분석")
                l_calc = min(1.0, r["density"]["light"] * (total_l / 47.0))
                c_calc = min(1.0, r["density"]["cctv"] * (total_c / 10.0))
                s_calc = min(1.0, r["density"]["store"] * (total_s / 9.0))
                
                st.progress(l_calc, text=f"💡 가로등 밀도: {int(l_calc*100)}%")
                st.progress(c_calc, text=f"🎥 CCTV 밀도: {int(c_calc*100)}%")
                st.progress(s_calc, text=f"🏪 편의점 밀도: {int(s_calc*100)}%")
                
        st.markdown(f'<div class="ai-guide-box">{r["guide"]}</div>', unsafe_allow_html=True)
        
        is_active = (st.session_state.current_route == r["id"])
        btn_lbl = "⭕ 이 경로를 선택하여 귀가 시작" if is_active else "▶️ 해당 경로로 전환 및 지도로 보기"
        if st.button(btn_lbl, key=f"btn_{r['id']}", use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state.current_route = r["id"]
            st.rerun()
        
    st.write("")
    if st.button("🔄 처음 화면으로 (검색 초기화)", use_container_width=True, key="r_back_home"):
        st.session_state.start_point = ""
        st.session_state.end_point = ""
        st.session_state.page = "home"
        st.rerun()
        