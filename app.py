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

div.st-key-header_home_button button p {
    color: #171717 !important;
    font-size: 48px !important;
    font-weight: 900 !important;
    letter-spacing: -2.5px !important;
}

div.st-key-header_home_button button:hover,
div.st-key-header_home_button button:hover p {
    background: transparent !important;
    color: #555555 !important;
    border: none !important;
}

/* 일반 버튼 및 다운로드 버튼 */
div.stButton > button,
div.stDownloadButton > button {
    background-color: #171717 !important;
    color: #FFFFFF !important;
    border: 1px solid #171717 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    opacity: 1 !important;
    min-height: 44px;
}

div.stButton > button p,
div.stDownloadButton > button p,
div.stButton > button span,
div.stDownloadButton > button span {
    color: #FFFFFF !important;
    opacity: 1 !important;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background-color: #333333 !important;
    color: #FFFFFF !important;
    border-color: #333333 !important;
}

div.stButton > button:active,
div.stDownloadButton > button:active {
    background-color: #444444 !important;
    color: #FFFFFF !important;
}

/* 비활성화 버튼 */
div.stButton > button:disabled,
div.stDownloadButton > button:disabled {
    background-color: #777777 !important;
    color: #FFFFFF !important;
    opacity: 0.75 !important;
}

/* 보조 텍스트 및 지표 */
.stCaption,
.stCaption p {
    color: #666666 !important;
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #666666 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #171717 !important;
}

/* Expander */
.streamlit-expanderHeader,
.streamlit-expanderHeader p {
    color: #333333 !important;
    font-weight: 600 !important;
}

/* 하단 Streamlit 장식 숨김 */
footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}
</style>
""")


# ============================================================
# 4. 세션 상태 초기화
# ============================================================

DEFAULTS = {
    "game_active": False,
    "game_over": False,
    "score": 0,
    "level": 1,
    "lives": MAX_LIVES,
    "started_at": None,
    "ended_at": None,
    "round_started_at": None,
    "base_color": (120, 140, 160),
    "different_color": (145, 140, 160),
    "target_index": 0,
    "grid_size": 3,
    "round_id": 0,
    "total_attempts": 0,
    "correct_answers": 0,
    "wrong_answers": 0,
    "reaction_times": [],
    "level_history": {},
    "current_streak": 0,
    "best_streak": 0,
    "max_level_reached": 1,
    "analysis_result": None,
    "analysis_error": None,
}

for key, default_value in DEFAULTS.items():
    if key not in st.session_state:
        if isinstance(default_value, (list, dict)):
            st.session_state[key] = default_value.copy()
        else:
            st.session_state[key] = default_value


# ============================================================
# 5. 홈 화면 이동
# ============================================================

def go_home():
    """상단 COLOR SENSE 로고를 누르면 시작 화면으로 이동합니다."""
    st.session_state.game_active = False
    st.session_state.game_over = False
    st.session_state.analysis_result = None
    st.session_state.analysis_error = None


# ============================================================
# 6. 난이도 및 타일 크기
# ============================================================

def get_grid_size(level):
    """레벨에 따라 3x3에서 최대 6x6까지 타일 수를 늘립니다."""
    if level <= 2:
        return 3
    if level <= 5:
        return 4
    if level <= 8:
        return 5
    return 6


def get_color_difference(level):
    """레벨이 높아질수록 두 색상의 차이를 줄입니다."""
    return max(5, round(38 - level * 1.8))


# ============================================================
# 7. 새로운 라운드 생성
# ============================================================

def create_new_round():
    level = st.session_state.level
    grid_size = get_grid_size(level)

    base_color = (
        random.randint(80, 170),
        random.randint(80, 170),
        random.randint(80, 170),
    )

    difference = get_color_difference(level)
    different_color = list(base_color)

    channel = random.randint(0, 2)
    direction = random.choice([-1, 1])

    # RGB 범위를 벗어나지 않도록 보정합니다.
    different_color[channel] = max(
        0,
        min(255, different_color[channel] + difference * direction),
    )
    different_color = tuple(different_color)

    total_tiles = grid_size * grid_size

    st.session_state.base_color = base_color
    st.session_state.different_color = different_color
    st.session_state.target_index = random.randrange(total_tiles)
    st.session_state.grid_size = grid_size
    st.session_state.round_started_at = time.time()
    st.session_state.round_id += 1


# ============================================================
# 8. 게임 시작 및 종료
# ============================================================

def start_game():
    """새 게임을 시작하고 이전 게임 기록을 초기화합니다."""
    st.session_state.score = 0
    st.session_state.level = 1
    st.session_state.lives = MAX_LIVES

    st.session_state.game_active = True
    st.session_state.game_over = False

    st.session_state.started_at = time.time()
    st.session_state.ended_at = None

    st.session_state.total_attempts = 0
    st.session_state.correct_answers = 0
    st.session_state.wrong_answers = 0

    st.session_state.reaction_times = []
    st.session_state.level_history = {}

    st.session_state.current_streak = 0
    st.session_state.best_streak = 0
    st.session_state.max_level_reached = 1

    st.session_state.analysis_result = None
    st.session_state.analysis_error = None

    create_new_round()


def end_game():
    st.session_state.game_active = False
    st.session_state.game_over = True
    st.session_state.ended_at = time.time()


# ============================================================
# 9. 레벨별 통계 기록
# ============================================================

def record_level_result(level, is_correct, reaction_time):
    history = st.session_state.level_history

    if level not in history:
        history[level] = {
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "reaction_times": [],
        }

    level_record = history[level]
    level_record["attempts"] += 1
    level_record["reaction_times"].append(round(reaction_time, 3))

    if is_correct:
        level_record["correct"] += 1
    else:
        level_record["wrong"] += 1


# ============================================================
# 10. 정답 및 오답 처리
# ============================================================

def check_answer(selected_index):
    if not st.session_state.game_active:
        return

    current_level = st.session_state.level

    reaction_time = max(
        0.0,
        time.time() - st.session_state.round_started_at,
    )

    st.session_state.total_attempts += 1
    st.session_state.reaction_times.append(round(reaction_time, 3))

    is_correct = selected_index == st.session_state.target_index

    record_level_result(
        current_level,
        is_correct,
        reaction_time,
    )

    if is_correct:
        st.session_state.correct_answers += 1
        st.session_state.score += 10 * current_level

        st.session_state.current_streak += 1
        st.session_state.best_streak = max(
            st.session_state.best_streak,
            st.session_state.current_streak,
        )

        st.session_state.level += 1
        st.session_state.max_level_reached = max(
            st.session_state.max_level_reached,
            st.session_state.level,
        )

    else:
        st.session_state.wrong_answers += 1
        st.session_state.lives -= 1
        st.session_state.current_streak = 0

        if st.session_state.lives <= 0:
            end_game()
            return

    create_new_round()


# ============================================================
# 11. 게임 결과 데이터 생성
# ============================================================

def make_game_report():
    total = st.session_state.total_attempts
    correct = st.session_state.correct_answers
    wrong = st.session_state.wrong_answers

    accuracy = (correct / total * 100) if total else 0

    reaction_times = st.session_state.reaction_times
    average_time = (
        sum(reaction_times) / len(reaction_times)
        if reaction_times else 0
    )

    if st.session_state.started_at and st.session_state.ended_at:
        duration = (
            st.session_state.ended_at
            - st.session_state.started_at
        )
    else:
        duration = 0

    level_statistics = {}

    for level, data in st.session_state.level_history.items():
        attempts = data["attempts"]
        level_accuracy = (
            data["correct"] / attempts * 100
            if attempts else 0
        )

        level_times = data["reaction_times"]
        level_average_time = (
            sum(level_times) / len(level_times)
            if level_times else 0
        )

        level_statistics[str(level)] = {
            "attempts": attempts,
            "correct": data["correct"],
            "wrong": data["wrong"],
            "accuracy": round(level_accuracy, 1),
            "average_reaction_time": round(level_average_time, 2),
        }

    return {
        "final_score": st.session_state.score,
        "max_level_reached": st.session_state.max_level_reached,
        "total_attempts": total,
        "correct_answers": correct,
        "wrong_answers": wrong,
        "accuracy_percent": round(accuracy, 1),
        "average_reaction_time_seconds": round(average_time, 2),
        "best_consecutive_correct": st.session_state.best_streak,
        "remaining_lives": st.session_state.lives,
        "game_duration_seconds": round(duration, 1),
        "level_statistics": level_statistics,
    }


# ============================================================
# 12. Groq AI 분석
# ============================================================

def analyze_game(game_data):
    """Groq API에 게임 통계를 보내 한국어 분석을 요청합니다."""

    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception as exc:
        raise ValueError(
            "GROQ_API_KEY를 찾을 수 없습니다. "
            "Streamlit Cloud의 Settings > Secrets에 API 키를 등록하세요."
        ) from exc

    if not api_key:
        raise ValueError("GROQ_API_KEY 값이 비어 있습니다.")

    client = Groq(
        api_key=api_key,
        timeout=45.0,
        max_retries=1,
    )

    system_prompt = """
당신은 COLOR SENSE 게임의 성과 분석가입니다.
사용자가 제공한 실제 게임 기록만을 근거로 한국어 분석 보고서를 작성하세요.

다음 항목을 포함하세요.
1. 종합 플레이 평가
2. 정답률 분석
3. 평균 반응 속도 분석
4. 난이도 및 레벨별 변화
5. 플레이 강점
6. 개선할 점
7. 다음 플레이를 위한 구체적인 조언

데이터에 없는 수치를 만들어내지 마세요.
기록이 부족한 항목은 판단하기 어렵다고 설명하세요.
친절하고 객관적인 어조를 사용하고 Markdown 제목과 목록으로 읽기 쉽게 작성하세요.
게임 결과만으로 사용자의 실제 시력이나 색각을 의학적으로 진단하지 마세요.
"""

    user_prompt = (
        "다음은 COLOR SENSE 게임 기록입니다.\n\n"
        + json.dumps(game_data, ensure_ascii=False, indent=2)
        + "\n\n이 기록을 분석해 개인별 게임 보고서를 작성해주세요."
    )

    response = client.chat.completions.create(
        model=AI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.5,
        max_tokens=1500,
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("AI가 분석 결과를 반환하지 않았습니다.")

    return result


# ============================================================
# 13. 상단 로고 및 공통 헤더
# ============================================================

def render_header():
    left, center, right = st.columns([1, 2, 1])

    with center:
        st.button(
            "COLOR SENSE",
            key="header_home_button",
            on_click=go_home,
        )

    render_html("""
    <div style="
        text-align:center;
        color:#777777;
        font-size:13px;
        letter-spacing:2px;
        margin:0 0 35px 0;
    ">
        HOW SHARP ARE YOUR EYES?
    </div>
    """)

    st.divider()


# ============================================================
# 14. 시작 화면
# ============================================================

def render_start_screen():
    render_html("""
    <div style="
        text-align:center;
        padding:30px 10px 25px 10px;
    ">
        <h2 style="
            font-size:25px;
            color:#171717;
            font-weight:800;
            margin-bottom:15px;
        ">
            FIND THE DIFFERENT COLOR
        </h2>

        <p style="
            color:#666666;
            line-height:1.8;
            font-size:16px;
            margin:0;
        ">
            Find the one tile with a different color.
            <br>
            You have 60 seconds and 3 lives.
        </p>
    </div>
    """)

    st.markdown("### HOW TO PLAY")

    st.markdown("""
    - 여러 색상 타일 중 다른 색상 하나를 찾으세요.
    - 정답을 맞히면 점수와 레벨이 올라갑니다.
    - 레벨이 높아질수록 색상 차이가 줄어듭니다.
    - 오답을 3번 선택하면 게임이 종료됩니다.
    - 제한 시간은 60초입니다.
    """)

    if st.button(
        "START GAME  →",
        type="primary",
        use_container_width=True,
        key="start_game_button",
    ):
        start_game()
        st.rerun()


# ============================================================
# 15. 컬러 타일 버튼 CSS
# ============================================================

def render_tile_button(index, color):
    """SELECT 글자 없이 컬러블록 자체를 클릭 버튼으로 만듭니다."""

    hex_color = "#{:02X}{:02X}{:02X}".format(*color)
    button_key = f"tile_{st.session_state.round_id}_{index}"

    # Streamlit 버튼을 실제 색상 타일처럼 표시합니다.
    render_html(f"""
    <style>
    div.st-key-{button_key} button {{
        background-color: {hex_color} !important;
        width: 100% !important;
        aspect-ratio: 1 / 1 !important;
        height: auto !important;
        min-height: 0 !important;
        padding: 0 !important;
        border: none !important;
        border-radius: 9px !important;
        box-shadow: none !important;
        color: transparent !important;
        font-size: 0 !important;
        transition: filter 0.15s ease;
    }}

    div.st-key-{button_key} button p {{
        color: transparent !important;
        font-size: 0 !important;
        line-height: 0 !important;
    }}

    div.st-key-{button_key} button:hover {{
        background-color: {hex_color} !important;
        filter: brightness(0.92);
        border: 2px solid rgba(0,0,0,0.2) !important;
    }}

    div.st-key-{button_key} button:active {{
        filter: brightness(0.85);
    }}
    </style>
    """)

    if st.button(
        f"Tile {index + 1}",
        key=button_key,
        use_container_width=True,
    ):
        check_answer(index)
        st.rerun()


# ============================================================
# 16. 게임 진행 화면
# ============================================================

def render_game_screen():
    elapsed = time.time() - st.session_state.started_at
    remaining = max(0, GAME_TIME - int(elapsed))

    if remaining <= 0:
        end_game()
        st.rerun()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("LEVEL", st.session_state.level)

    with col2:
        st.metric("SCORE", st.session_state.score)

    with col3:
        st.metric("TIME", f"{remaining}s")

    hearts = "❤️ " * st.session_state.lives
    empty_hearts = "🖤 " * (MAX_LIVES - st.session_state.lives)

    render_html(f"""
    <div style="
        text-align:center;
        margin:18px 0 10px 0;
        color:#444444;
        font-weight:600;
    ">
        LIVES &nbsp; {hearts}{empty_hearts}
    </div>
    """)

    render_html("""
    <div style="
        text-align:center;
        color:#666666;
        font-size:15px;
        margin:15px 0 20px 0;
    ">
        Find the tile with a different color.
    </div>
    """)

    grid_size = st.session_state.grid_size
    base_color = st.session_state.base_color
    different_color = st.session_state.different_color
    target_index = st.session_state.target_index

    for row in range(grid_size):
        columns = st.columns(grid_size, gap="small")

        for col in range(grid_size):
            index = row * grid_size + col
            color = (
                different_color
                if index == target_index
                else base_color
            )

            with columns[col]:
                render_tile_button(index, color)

    st.caption(
        f"CORRECT: {st.session_state.correct_answers}"
        f"  |  WRONG: {st.session_state.wrong_answers}"
    )


# ============================================================
# 17. 게임 종료 및 결과 화면
# ============================================================

def render_game_over_screen():
    render_html("""
    <div style="
        text-align:center;
        padding:30px 10px 15px 10px;
    ">
        <h1 style="
            font-size:38px;
            font-weight:900;
            color:#333333;
            margin-bottom:15px;
        ">
            GAME OVER
        </h1>

        <p style="
            color:#666666;
            font-size:16px;
        ">
            Great effort! How sharp were your eyes?
        </p>
    </div>
    """)

    st.divider()

    report = make_game_report()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("FINAL SCORE", st.session_state.score)
        st.metric("ACCURACY", f"{report['accuracy_percent']}%")

    with col2:
        st.metric(
            "REACHED LEVEL",
            st.session_state.max_level_reached,
        )
        st.metric(
            "AVG. RESPONSE",
            f"{report['average_reaction_time_seconds']}s",
        )

    with st.expander("VIEW GAME STATISTICS"):
        st.write(f"총 시도 횟수: {report['total_attempts']}")
        st.write(f"정답 횟수: {report['correct_answers']}")
        st.write(f"오답 횟수: {report['wrong_answers']}")
        st.write(
            "최고 연속 정답: "
            f"{report['best_consecutive_correct']}"
        )
        st.write(
            f"플레이 시간: {report['game_duration_seconds']}초"
        )
        st.write("레벨별 통계")
        st.json(report["level_statistics"])

    st.divider()

    render_html("""
    <div style="
        text-align:center;
        padding:15px 5px;
    ">
        <div style="
            color:#666666;
            font-size:11px;
            font-weight:800;
            letter-spacing:1.5px;
        ">
            GROQ POWERED AI
        </div>

        <div style="
            color:#222222;
            font-size:20px;
            font-weight:800;
            margin-top:8px;
        ">
            AI PERFORMANCE ANALYSIS
        </div>

        <p style="
            color:#666666;
            font-size:13px;
        ">
            Analyze your gameplay and discover your strengths.
        </p>
    </div>
    """)

    render_html("""
    <div style="
        background:#FFFFFF;
        border:1px solid #E5E5E5;
        border-radius:14px;
        padding:22px;
        margin:10px 0 15px 0;
    ">
        <b style="color:#222222;">
            YOUR PERSONAL GAME REPORT
        </b>

        <p style="
            color:#555555;
            font-size:13px;
            margin:10px 0 0 0;
        ">
            AI가 실제 플레이 기록을 바탕으로
            정답률, 반응 속도, 난이도별 성과를 분석합니다.
        </p>
    </div>
    """)

    # AI 분석 실행
    if st.button(
        "✦ ANALYZE MY GAME WITH AI",
        type="primary",
        use_container_width=True,
        key="analyze_game_button",
        disabled=st.session_state.analysis_result is not None,
    ):
        with st.spinner("Groq AI is analyzing your gameplay..."):
            try:
                st.session_state.analysis_result = analyze_game(report)
                st.session_state.analysis_error = None
            except Exception as error:
                st.session_state.analysis_error = str(error)

        st.rerun()

    # 오류가 발생하면 오류 내용을 표시하고 재시도 가능하게 합니다.
    if st.session_state.analysis_error:
        st.error("AI 분석에 실패했습니다. 오류 내용을 확인해주세요.")
        st.code(st.session_state.analysis_error)

        if st.button(
            "RETRY AI ANALYSIS",
            use_container_width=True,
            key="retry_ai_button",
        ):
            st.session_state.analysis_error = None
            st.rerun()

    # AI 분석 결과
    if st.session_state.analysis_result:
        st.success("AI 분석이 완료되었습니다!")

        with st.container(border=True):
            st.markdown("### ✦ AI PERFORMANCE REPORT")
            st.markdown(st.session_state.analysis_result)

        full_report = (
            "COLOR SENSE - AI PERFORMANCE REPORT\n\n"
            + json.dumps(report, ensure_ascii=False, indent=2)
            + "\n\n"
            + st.session_state.analysis_result
        )

        st.download_button(
            label="DOWNLOAD AI REPORT",
            data=full_report,
            file_name="color_sense_ai_report.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_ai_report_button",
        )

    st.write("")

    if st.button(
        "PLAY AGAIN  ↻",
        use_container_width=True,
        key="play_again_button",
    ):
        start_game()
        st.rerun()


# ============================================================
# 18. 하단 푸터
# ============================================================

def render_footer():
    render_html("""
    <div style="
        text-align:center;
        color:#777777;
        font-size:11px;
        letter-spacing:1.5px;
        padding:25px 0 15px 0;
    ">
        COLOR SENSE © 2026
        <br><br>
        TRAIN YOUR EYES. DISCOVER COLORS.
    </div>
    """)


# ============================================================
# 19. 메인 앱
# ============================================================

@st.fragment(run_every="1s")
def main_app():
    render_header()

    if st.session_state.game_active:
        render_game_screen()

    elif st.session_state.game_over:
        render_game_over_screen()

    else:
        render_start_screen()

    render_footer()


# ============================================================
# 20. 실행
# ============================================================

main_app()
