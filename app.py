import random
import time
import json
import textwrap

import streamlit as st
from groq import Groq


# ============================================================
# 1. 페이지 및 게임 기본 설정
# ============================================================

st.set_page_config(
    page_title="COLOR SENSE",
    page_icon="🎨",
    layout="centered",
)

GAME_TIME = 60
MAX_LIVES = 3

# Groq에서 사용할 모델.
# 계정에서 이 모델을 사용할 수 없다면 Groq Console의 Models에서
# 사용 가능한 모델 ID를 확인한 뒤 이 값을 변경하세요.
AI_MODEL = "openai/gpt-oss-20b"


# ============================================================
# 2. HTML 출력 도우미
#    textwrap.dedent()로 HTML 들여쓰기가 코드 블록으로
#    표시되는 문제를 방지합니다.
# ============================================================

def render_html(content):
    """들여쓰기를 정리한 HTML을 Streamlit 화면에 출력합니다."""
    st.markdown(
        textwrap.dedent(content).strip(),
        unsafe_allow_html=True,
    )


# ============================================================
# 3. 전체 디자인 CSS
# ============================================================

render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

.stApp {
    background-color: #F7F7F5;
    color: #333333;
    font-family: 'Inter', sans-serif;
}

/* 기본 텍스트 가독성 */
.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stMarkdown span {
    color: #444444;
}

.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4 {
    color: #222222 !important;
    font-weight: 800;
}

.stMarkdown ul li {
    color: #444444 !important;
    font-weight: 500;
    line-height: 1.9;
}

/* 상단 로고 버튼 */
div.st-key-header_home_button {
    display: flex;
    justify-content: center;
}

div.st-key-header_home_button button {
    width: auto !important;
    min-height: 72px !important;
    padding: 0 8px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #171717 !important;
    font-size: 48px !important;
    font-weight: 900 !important;
    letter-spacing: -2.5px !important;
}
