import streamlit as st
import pandas as pd
import joblib
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster
import plotly.graph_objects as go

# ─────────────────────────────────────────────
#  페이지 설정
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="지진 황무지 // 터미널 v0.7",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
#  글로벌 스타일 — 포스트 아포칼립스
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Bebas+Neue&family=Noto+Sans+KR:wght@300;400;700&display=swap');

html, body, [class*="css"] {
    background-color: #030403 !important;
    color: #7a8a62 !important;
    font-family: 'Noto Sans KR', sans-serif !important;
}

/* CRT 스캔라인 */
body::after {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 3px,
        rgba(0,0,0,0.13) 3px,
        rgba(0,0,0,0.13) 4px
    );
    pointer-events: none;
    z-index: 99999;
}

/* 비네트 효과 */
body::before {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.72) 100%);
    pointer-events: none;
    z-index: 99998;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 1.2rem 2rem !important;
    max-width: 100% !important;
}

/* ── 타이틀 ── */
.title-ko {
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 700;
    font-size: clamp(1.6rem, 3.5vw, 3rem);
    letter-spacing: -0.01em;
    color: #8ab800 !important;
    text-shadow: 0 0 14px #8ab80040, 0 0 40px #8ab80018;
    margin: 0;
    line-height: 1;
}

.title-en {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(3rem, 7vw, 6.5rem);
    letter-spacing: 0.1em;
    color: #5a6a38 !important;
    margin: 0;
    line-height: 0.9;
    opacity: 0.35;
}

.sys-status {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.58rem;
    color: #2e3d1e !important;
    letter-spacing: 0.3em;
    margin-top: 0.5rem;
}

.divider {
    border: none;
    border-top: 1px solid #1a2010;
    margin: 0.8rem 0 1rem;
}

/* ── 패널 ── */
.panel {
    background: #060806;
    border: 1px solid #171f10;
    border-left: 2px solid #2e3d1e;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}

.panel-lbl {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.52rem;
    letter-spacing: 0.35em;
    color: #2e3d1e !important;
    margin-bottom: 0.5rem;
}

/* ── 좌표 박스 ── */
.coord-row {
    display: flex;
    gap: 0;
    margin-bottom: 0.6rem;
    border: 1px solid #171f10;
}
.coord-cell {
    flex: 1;
    padding: 0.5rem 0.8rem;
    border-right: 1px solid #171f10;
}
.coord-cell:last-child { border-right: none; }
.coord-key {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.5rem;
    letter-spacing: 0.3em;
    color: #2e3d1e !important;
    display: block;
    margin-bottom: 0.1rem;
}
.coord-val {
    font-family: 'Share Tech Mono', monospace;
    font-size: 1rem;
    color: #8ab800 !important;
    text-shadow: 0 0 6px #8ab80033;
}

/* ── 통계 스트립 ── */
.stat-row {
    display: flex;
    gap: 1px;
    margin: 0.5rem 0 0.8rem;
}
.stat-cell {
    flex: 1;
    background: #060806;
    border: 1px solid #141a0e;
    padding: 0.5rem 0.6rem;
    text-align: center;
}
.stat-num {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.6rem;
    color: #8ab800 !important;
    line-height: 1;
    text-shadow: 0 0 8px #8ab80025;
}
.stat-lbl {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.48rem;
    letter-spacing: 0.25em;
    color: #2e3d1e !important;
    margin-top: 0.1rem;
}

/* ── 위협 등급 ── */
.threat-high {
    background: #0e0604;
    border: 1px solid #5a1500;
    border-left: 3px solid #cc2200;
    padding: 0.9rem 1.2rem;
    animation: flicker 5s infinite;
}
.threat-high .t-grade {
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 700;
    font-size: 1.4rem;
    color: #cc3311 !important;
    text-shadow: 0 0 10px #cc221133;
}
.threat-high .t-desc {
    font-size: 0.75rem;
    color: #7a2200 !important;
    margin-top: 0.3rem;
    line-height: 1.5;
    font-weight: 300;
}

.threat-mid {
    background: #0a0900;
    border: 1px solid #4a3800;
    border-left: 3px solid #9a7500;
    padding: 0.9rem 1.2rem;
}
.threat-mid .t-grade {
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 700;
    font-size: 1.4rem;
    color: #9a7500 !important;
    text-shadow: 0 0 8px #9a750025;
}
.threat-mid .t-desc {
    font-size: 0.75rem;
    color: #5a4400 !important;
    margin-top: 0.3rem;
    line-height: 1.5;
    font-weight: 300;
}

.threat-safe {
    background: #03080a;
    border: 1px solid #0e3018;
    border-left: 3px solid #1a5a28;
    padding: 0.9rem 1.2rem;
}
.threat-safe .t-grade {
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 700;
    font-size: 1.4rem;
    color: #246b36 !important;
    text-shadow: 0 0 8px #1a5a2820;
}
.threat-safe .t-desc {
    font-size: 0.75rem;
    color: #144020 !important;
    margin-top: 0.3rem;
    line-height: 1.5;
    font-weight: 300;
}

@keyframes flicker {
    0%,94%,100% { opacity:1; }
    95% { opacity:0.65; }
    96% { opacity:1; }
    97.5% { opacity:0.4; }
    98% { opacity:1; }
}

/* ── 티커 ── */
.ticker {
    border-top: 1px solid #141a0e;
    border-bottom: 1px solid #141a0e;
    padding: 0.28rem 0;
    overflow: hidden;
    margin-bottom: 1rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.62rem;
    color: #2e3d1e !important;
    letter-spacing: 0.18em;
    white-space: nowrap;
    background: #040504;
}

/* ── 슬라이더 ── */
.stSlider > div > div > div { background: #1a2010 !important; }
.stSlider > div > div > div > div {
    background: #8ab800 !important;
    box-shadow: 0 0 4px #8ab80055 !important;
}
[data-baseweb="slider"] * { color: #4a5a30 !important; }

/* ── 지도 범례 ── */
.map-legend {
    display: flex;
    gap: 1.5rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.58rem;
    color: #2e3d1e;
    margin-top: 0.4rem;
    padding: 0.3rem 0.4rem;
    border-top: 1px solid #141a0e;
}

/* ── 신호 바 ── */
.sig { display:inline-flex; gap:2px; align-items:flex-end; height:13px; margin-right:6px; }
.sig span { display:inline-block; width:3px; background:#246b36; animation:sig 1.4s ease-in-out infinite; }
.sig span:nth-child(1){ height:3px; animation-delay:0s; }
.sig span:nth-child(2){ height:6px; animation-delay:0.2s; }
.sig span:nth-child(3){ height:10px; animation-delay:0.4s; }
.sig span:nth-child(4){ height:13px; animation-delay:0.6s; }
@keyframes sig { 0%,100%{opacity:1;} 50%{opacity:0.2;} }

.blink { animation: bk 1.8s step-start infinite; }
@keyframes bk { 50%{opacity:0;} }

h1,h2,h3 {
    font-family: 'Noto Sans KR', sans-serif !important;
    color: #4a5a30 !important;
    font-weight: 700 !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  에셋 로드
# ─────────────────────────────────────────────
@st.cache_resource
def load_assets():
    try:
        model  = joblib.load('earthquake_kmeans_model.pkl')
        scaler = joblib.load('scaler.pkl')
        data   = pd.read_csv('processed_earthquake_data.csv')
        return model, scaler, data
    except FileNotFoundError as e:
        st.error(f"파일 없음: {e.filename}")
        return None, None, None

model, scaler, df = load_assets()

# ─────────────────────────────────────────────
#  헤더
# ─────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:0.2rem;">
  <div class="sys-status">
    지진 위협 분석 터미널
    &nbsp;|&nbsp; 빌드 0.7.3-알파
    &nbsp;|&nbsp; 상태:&nbsp;<span style="color:#246b36;">온라인</span>
    &nbsp;&nbsp;
    <span class="sig"><span></span><span></span><span></span><span></span></span>
  </div>
  <div class="title-en">SEISMIC WASTELAND</div>
  <div class="title-ko">지진 황무지 — 전지구 지각 위협 분석 시스템</div>
</div>
<hr class="divider">
""", unsafe_allow_html=True)

# 티커
msgs = [
    "⚠ 마지막 주요 사건: 갱신 중",
    "◈ 태평양 환태평양 조산대에서 이상 지각 압력 감지됨",
    "◈ 군집 분석 가동 중: 활성 위협 구역 3곳",
    "⚠ 모든 좌표는 근사값임을 주의",
    "◈ 방사선 수치: 정상 ◈ 지반 안정성: 가변",
    "⚠ 제한 구역 단층선 접근 금지",
    "◈ 생존 프로토콜 7-C 발동 중 ◈ 경계 유지",
]
st.markdown(f"""
<div class="ticker">
&nbsp;&nbsp;&nbsp;{'&nbsp;&nbsp;&nbsp;&nbsp;◈&nbsp;&nbsp;&nbsp;&nbsp;'.join(msgs * 4)}
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  메인
# ─────────────────────────────────────────────
if df is not None:

    if 'clicked_lat' not in st.session_state:
        st.session_state['clicked_lat'] = 37.0
    if 'clicked_lon' not in st.session_state:
        st.session_state['clicked_lon'] = 127.0

    left, right = st.columns([2, 3], gap="medium")

    # ════════════════════════════
    #  왼쪽: 분석 패널
    # ════════════════════════════
    with left:
        lat = st.session_state['clicked_lat']
        lon = st.session_state['clicked_lon']

        # 좌표 표시
        st.markdown(f"""
        <div class="panel">
          <div class="panel-lbl">// 타겟 좌표 //</div>
          <div class="coord-row">
            <div class="coord-cell">
              <span class="coord-key">위도</span>
              <span class="coord-val">{lat:+.4f}°</span>
            </div>
            <div class="coord-cell">
              <span class="coord-key">경도</span>
              <span class="coord-val">{lon:+.4f}°</span>
            </div>
            <div class="coord-cell" style="flex:0.8;">
              <span class="coord-key">그리드</span>
              <span class="coord-val" style="font-size:0.72rem;">{abs(lat):.1f}{'N' if lat>=0 else 'S'}/{abs(lon):.1f}{'E' if lon>=0 else 'W'}</span>
            </div>
          </div>
          <div class="panel-lbl" style="margin:0;">↑ 오른쪽 지도를 클릭하면 자동 업데이트</div>
        </div>
        """, unsafe_allow_html=True)

        # 반경 슬라이더
        st.markdown('<div class="panel-lbl">// 분석 반경 (도) //</div>', unsafe_allow_html=True)
        search_range = st.slider("", min_value=1, max_value=10, value=5,
                                  key="radius", label_visibility="collapsed")

        # 데이터 필터
        near_df = df[
            (df['위도'] >= lat - search_range) & (df['위도'] <= lat + search_range) &
            (df['경도'] >= lon - search_range) & (df['경도'] <= lon + search_range)
        ]

        # 통계
        count     = len(near_df)
        avg_mag   = near_df['규모'].mean()   if not near_df.empty else 0.0
        avg_depth = near_df['진원깊이'].mean() if not near_df.empty else 0.0
        st.markdown(f"""
        <div class="stat-row">
          <div class="stat-cell">
            <div class="stat-num">{count}</div>
            <div class="stat-lbl">감지 건수</div>
          </div>
          <div class="stat-cell">
            <div class="stat-num">{avg_mag:.1f}</div>
            <div class="stat-lbl">평균 규모</div>
          </div>
          <div class="stat-cell">
            <div class="stat-num">{avg_depth:.0f}</div>
            <div class="stat-lbl">평균 깊이 km</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # 위협 등급
        st.markdown('<div class="panel-lbl" style="margin-top:0.5rem;">// 위협 등급 판정 //</div>',
                    unsafe_allow_html=True)

        if not near_df.empty:
            main_cluster = near_df['cluster'].value_counts(normalize=True).idxmax()
        else:
            main_cluster = 2

        if main_cluster == 1:
            st.markdown("""
            <div class="threat-high">
              <div class="t-grade">⚠ 위협 등급: 위험 (HIGH)</div>
              <div class="t-desc">이 구역에서 강력한 에너지의 지진 활동 패턴이<br>
              반복적으로 감지됩니다. 비필수 인원 즉시 대피.</div>
            </div>""", unsafe_allow_html=True)
        elif main_cluster == 0:
            st.markdown("""
            <div class="threat-mid">
              <div class="t-grade">◈ 위협 등급: 주의 (MODERATE)</div>
              <div class="t-desc">중간 규모의 지진 활동 패턴이 감지되는 지역.<br>
              표준 경계 태세를 유지하십시오.</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="threat-safe">
              <div class="t-grade">✓ 위협 등급: 안전 (LOW)</div>
              <div class="t-desc">지진 활동 강도가 낮고 안정적인 패턴 유지 중.<br>
              해당 구역 거주 가능 판정.</div>
            </div>""", unsafe_allow_html=True)

        # 도넛 차트
        st.markdown('<div class="panel-lbl" style="margin-top:1rem;">// 전지구 패턴 분포 //</div>',
                    unsafe_allow_html=True)

        cc = df['cluster'].value_counts().reset_index()
        cc.columns = ['cluster', 'count']
        cc['label'] = cc['cluster'].map({0: '주의', 1: '위험', 2: '안전'})

        fig = go.Figure(data=[go.Pie(
            labels=cc['label'],
            values=cc['count'],
            hole=0.58,
            marker=dict(
                colors=['#9a7500', '#cc2200', '#246b36'],
                line=dict(color='#030403', width=4)
            ),
            textfont=dict(family='Share Tech Mono', size=9, color='#4a5a30'),
            hovertemplate='<b>%{label}</b><br>%{percent}<extra></extra>'
        )])
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0, r=0, t=8, b=8),
            height=200,
            showlegend=True,
            legend=dict(
                font=dict(family='Share Tech Mono', size=8, color='#2e3d1e'),
                bgcolor='rgba(0,0,0,0)',
                orientation='h', x=0.1, y=-0.12
            ),
            annotations=[
                dict(text=f"<b>{len(df):,}</b>", x=0.5, y=0.54,
                     font_size=17, font_family='Bebas Neue', font_color='#8ab800', showarrow=False),
                dict(text="총 건수", x=0.5, y=0.4,
                     font_size=8, font_family='Share Tech Mono', font_color='#2e3d1e', showarrow=False)
            ]
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # ════════════════════════════
    #  오른쪽: 지도
    # ════════════════════════════
    with right:
        st.markdown("""
        <div class="panel-lbl" style="margin-bottom:0.4rem;">
          // 전지구 실시간 지진 활동 지도 &nbsp;|&nbsp; 군집 오버레이 //
          &nbsp;&nbsp;<span class="blink" style="color:#246b36;font-family:'Share Tech Mono',monospace;font-size:0.58rem;">● 실시간</span>
        </div>
        """, unsafe_allow_html=True)

        m = folium.Map(
            location=[lat, lon],
            zoom_start=4,
            tiles='https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
            attr='CartoDB',
            prefer_canvas=True
        )

        m.get_root().header.add_child(folium.Element("""
        <style>
            .leaflet-container { background: #020303 !important; }
            .leaflet-popup-content-wrapper {
                background: #060806 !important;
                border: 1px solid #1a2010 !important;
                border-radius: 0 !important;
                color: #7a8a62 !important;
                font-family: 'Share Tech Mono', monospace !important;
                font-size: 11px !important;
                box-shadow: none !important;
            }
            .leaflet-popup-tip { background: #060806 !important; }
        </style>
        """))

        mc = MarkerCluster(
            options={'maxClusterRadius': 40, 'spiderfyOnMaxZoom': True, 'showCoverageOnHover': False}
        ).add_to(m)

        df_sample = df.sample(n=min(1200, len(df)), random_state=42)
        cmap = {0: '#9a7500', 1: '#cc2200', 2: '#246b36'}

        for _, row in df_sample.iterrows():
            c = cmap.get(row['cluster'], '#2e3d1e')
            folium.CircleMarker(
                location=[row['위도'], row['경도']],
                radius=3,
                color=c, fill=True, fill_color=c,
                fill_opacity=0.65, weight=0.4,
                popup=folium.Popup(
                    f"<b>규모</b> {row['규모']}<br><b>깊이</b> {row['진원깊이']} km",
                    max_width=130
                )
            ).add_to(mc)

        # 크로스헤어
        folium.Marker(
            location=[lat, lon],
            popup="◈ 분석 타겟",
            icon=folium.DivIcon(
                html='<div style="font-family:Share Tech Mono,monospace;font-size:20px;color:#8ab800;'
                     'text-shadow:0 0 6px #8ab80088;transform:translate(-50%,-50%);">⊕</div>',
                icon_size=(20,20), icon_anchor=(10,10)
            )
        ).add_to(m)

        # 반경 원
        folium.Circle(
            location=[lat, lon],
            radius=search_range * 111000,
            color='#8ab800', fill=True, fill_color='#8ab800',
            fill_opacity=0.03, weight=0.8, dash_array='5 4'
        ).add_to(m)

        map_data = st_folium(m, width="100%", height=600, key="eq_map")

        if map_data and map_data.get("last_clicked"):
            clicked = map_data["last_clicked"]
            if (st.session_state['clicked_lat'] != clicked["lat"] or
                    st.session_state['clicked_lon'] != clicked["lng"]):
                st.session_state['clicked_lat'] = clicked["lat"]
                st.session_state['clicked_lon'] = clicked["lng"]

        st.markdown("""
        <div class="map-legend">
          <span><span style="color:#cc2200;">●</span> 위험</span>
          <span><span style="color:#9a7500;">●</span> 주의</span>
          <span><span style="color:#246b36;">●</span> 안전</span>
          <span style="margin-left:auto;"><span style="color:#8ab800;">⊕</span> 분석 타겟</span>
        </div>
        """, unsafe_allow_html=True)

    # ─────────────────────────────────────────────
    #  하단: 규모 분포 차트
    # ─────────────────────────────────────────────
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown('<div class="panel-lbl">// 규모 빈도 분포 — 구역 데이터 //</div>', unsafe_allow_html=True)

    plot_df = near_df if not near_df.empty else df.sample(n=min(300, len(df)), random_state=7)
    mc2 = plot_df['규모'].round(1).value_counts().sort_index().reset_index()
    mc2.columns = ['magnitude', 'count']

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=mc2['magnitude'], y=mc2['count'],
        marker=dict(
            color=mc2['magnitude'],
            colorscale=[[0.0,'#0e2010'],[0.35,'#4a5a30'],[0.65,'#9a7500'],[0.85,'#cc3311'],[1.0,'#990000']],
            line=dict(width=0)
        ),
        hovertemplate='<b>규모 %{x}</b><br>건수: %{y}<extra></extra>'
    ))
    fig2.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#040504',
        height=180,
        margin=dict(l=30, r=10, t=6, b=30),
        xaxis=dict(
            color='#2e3d1e', gridcolor='#0e1208',
            tickfont=dict(family='Share Tech Mono', size=8),
            title=dict(text='규모', font=dict(family='Share Tech Mono', size=8, color='#2e3d1e'))
        ),
        yaxis=dict(
            color='#2e3d1e', gridcolor='#0e1208',
            tickfont=dict(family='Share Tech Mono', size=8),
            title=dict(text='건수', font=dict(family='Share Tech Mono', size=8, color='#2e3d1e'))
        ),
        bargap=0.06,
    )
    st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})

    # 푸터
    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace;font-size:0.5rem;color:#1a2010;
                text-align:center;margin-top:0.8rem;letter-spacing:0.18em;">
      지진 황무지 터미널 v0.7.3 &nbsp;|&nbsp;
      데이터: 처리된 지진 아카이브 &nbsp;|&nbsp;
      엔진: K-평균 군집화 AI &nbsp;|&nbsp;
      생존 목적 전용 &nbsp;|&nbsp;
      ⚠ 모든 위험도 평가는 확률적 추정치이며 안전을 보장하지 않음
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div style="text-align:center;padding:4rem;font-family:'Share Tech Mono',monospace;">
      <div style="font-family:'Bebas Neue',sans-serif;font-size:4rem;color:#8b1500;
                  text-shadow:0 0 15px #8b150044;">시스템 오류</div>
      <div style="color:#2e3d1e;font-size:0.75rem;margin-top:1rem;letter-spacing:0.2em;">
        필수 파일을 찾을 수 없음<br>
        earthquake_kmeans_model.pkl &nbsp;|&nbsp; scaler.pkl &nbsp;|&nbsp; processed_earthquake_data.csv
      </div>
    </div>
    """, unsafe_allow_html=True)