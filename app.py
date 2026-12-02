
import streamlit as st
import random
import time
import json
from groq import Groq


# ==================================================
# 1. 페이지 기본 설정
# ==================================================

st.set_page_config(
    page_title="COLOR SENSE",
    page_icon="🎨",
    layout="centered"
)

GAME_TIME = 60
MAX_LIVES = 3

# Groq AI 모델
AI_MODEL = "openai/gpt-oss-20b"


# ==================================================
# 2. 디자인 CSS
# ==================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    .stApp {
        background-color: #F7F7F5;
        font-family: 'Inter', sans-serif;
    }

    .main-title {
        font-size: 52px;
        font-weight: 900;
        letter-spacing: -3px;
        color: #171717;
        text-align: center;
        margin-top: 15px;
        margin-bottom: 0;
    }

    .sub-title {
        text-align: center;
        color: #888888;
        font-size: 13px;
        letter-spacing: 2px;
        margin-bottom: 35px;
    }

    .stat-card {
        background: #FFFFFF;
        padding: 15px 5px;
        border: 1px solid #E5E5E5;
        border-radius: 12px;
        text-align: center;
    }

    .stat-label {
        color: #888888;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.2px;
    }

    .stat-value {
        color: #171717;
        font-size: 26px;
        font-weight: 800;
        margin-top: 5px;
    }

    .instruction {
        text-align: center;
        color: #555555;
        font-size: 15px;
        margin: 25px 0 20px 0;
    }

    .color-tile {
        width: 100%;
        aspect-ratio: 1 / 1;
        border-radius: 8px;
        border: 1px solid rgba(0,0,0,0.04);
        margin-bottom: 5px;
    }

    .result-box {
        background: white;
        border: 1px solid #E5E5E5;
        border-radius: 16px;
        padding: 25px;
        text-align: center;
    }

    .section-label {
        color: #888888;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
    }

    .ai-box {
        background: #FFFFFF;
        border: 1px solid #E5E5E5;
        border-radius: 14px;
        padding: 22px;
        margin-top: 15px;
    }

    .ai-heading {
        color: #171717;
        font-size: 19px;
        font-weight: 800;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 700;
        min-height: 42px;
        border: 1px solid #222222;
    }

    div.stButton > button[kind="primary"] {
        background-color: #171717;
        color: white;
    }

    div.stButton > button:hover {
        border-color: #777777;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header {
        visibility: hidden;
    }

    
/* ==========================================
   TEXT VISIBILITY IMPROVEMENT
   전체 텍스트 가독성 개선
========================================== */

/* 기본 텍스트 색상 */
.stApp {
    color: #333333;
}

/* 일반 Markdown 텍스트 */
.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stMarkdown span {
    color: #444444;
}

/* Markdown 제목 */
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4 {
    color: #222222 !important;
    font-weight: 800;
}

/* HOW TO PLAY 제목 및 설명 */
.stMarkdown h3 {
    color: #222222 !important;
}

.stMarkdown ul li {
    color: #444444 !important;
    font-weight: 500;
    line-height: 1.9;
}

/* GAME OVER 및 일반 제목 */
h1, h2, h3 {
    color: #222222;
}

/* Streamlit 데이터 레이블 */
div[data-testid="stMetricLabel"] {
    color: #666666 !important;
}

div[data-testid="stMetricLabel"] p {
    color: #666666 !important;
    font-weight: 700;
}

/* Streamlit 데이터 숫자 */
div[data-testid="stMetricValue"] {
    color: #171717 !important;
}

/* Expander 제목 */
.streamlit-expanderHeader,
.streamlit-expanderHeader p {
    color: #333333 !important;
    font-weight: 600;
}

/* 버튼 외부의 일반 설명 */
.stCaption,
.stCaption p {
    color: #666666 !important;
}

/* AI 분석 관련 보조 텍스트 */
.ai-heading {
    color: #222222 !important;
}

.section-label {
    color: #666666 !important;
}

.instruction {
    color: #444444 !important;
}

/* 페이지 하단 정보 */


/* ==========================================
   BUTTON TEXT VISIBILITY
   버튼 기본 글자색 및 호버 효과 개선
========================================== */

/* 일반 버튼 및 다운로드 버튼 */
div.stButton > button,
div.stDownloadButton > button {
    background-color: #171717 !important;
    color: #FFFFFF !important;
    border: 1px solid #171717 !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

/* 버튼 내부 텍스트 */
div.stButton > button p,
div.stDownloadButton > button p,
div.stButton > button span,
div.stDownloadButton > button span {
    color: #FFFFFF !important;
    opacity: 1 !important;
}

/* 마우스를 올렸을 때 */
div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background-color: #333333 !important;
    color: #FFFFFF !important;
    border-color: #333333 !important;
}

/* 호버 시 내부 텍스트 */
div.stButton > button:hover p,
div.stDownloadButton > button:hover p,
div.stButton > button:hover span,
div.stDownloadButton > button:hover span {
    color: #FFFFFF !important;
}

/* 버튼 클릭 시 */
div.stButton > button:active,
div.stDownloadButton > button:active {
    background-color: #444444 !important;
    color: #FFFFFF !important;
}

/* 비활성화 버튼도 글자 가독성 유지 */
div.stButton > button:disabled,
div.stDownloadButton > button:disabled {
    background-color: #777777 !important;
    color: #FFFFFF !important;
    opacity: 0.7 !important;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. 게임 데이터 초기화
# ==================================================

DEFAULTS = {
    "game_active": False,
    "game_over": False,

    "score": 0,
    "level": 1,
    "lives": MAX_LIVES,

    "started_at": None,
    "round_started_at": None,

    "base_color": (100, 150, 180),
    "different_color": (130, 150, 180),

    "target_index": 0,
    "grid_size": 3,
    "round_id": 0,

    # 전체 게임 기록
    "total_attempts": 0,
    "correct_answers": 0,
    "wrong_answers": 0,

    "reaction_times": [],
    "level_history": {},

    "current_streak": 0,
    "best_streak": 0,

    "max_level_reached": 1,

    # AI 분석 결과
    "analysis_result": None,
    "analysis_error": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 4. 난이도 설정
# ==================================================

def get_grid_size(level):

    if level <= 2:
        return 3

    elif level <= 5:
        return 4

    elif level <= 8:
        return 5

    else:
        return 6


def get_color_difference(level):

    # 레벨이 높아질수록 색상 차이가 작아짐
    return max(5, round(38 - level * 1.8))


# ==================================================
# 5. 새로운 라운드 생성
# ==================================================

def create_new_round():

    level = st.session_state.level

    grid_size = get_grid_size(level)

    total_tiles = grid_size * grid_size

    # 기본 색상 생성
    base_color = (
        random.randint(80, 170),
        random.randint(80, 170),
        random.randint(80, 170)
    )

    # 색상 차이 결정
    difference = get_color_difference(level)

    # 기본 색상을 복사
    different_color = list(base_color)

    # RGB 중 하나를 무작위 선택
    channel = random.randint(0, 2)

    # 색상을 밝게 또는 어둡게 변경
    direction = random.choice([-1, 1])

    different_color[channel] += difference * direction

    different_color = tuple(different_color)

    # 다른 색상의 위치 선택
    target_index = random.randint(0, total_tiles - 1)

    # 게임 데이터 저장
    st.session_state.base_color = base_color
    st.session_state.different_color = different_color

    st.session_state.target_index = target_index
    st.session_state.grid_size = grid_size

    # 라운드 시작 시간 기록
    st.session_state.round_started_at = time.time()

    st.session_state.round_id += 1


# ==================================================
# 6. 게임 시작
# ==================================================

def start_game():

    # 기본 점수 초기화
    st.session_state.score = 0
    st.session_state.level = 1
    st.session_state.lives = MAX_LIVES

    # 게임 상태 초기화
    st.session_state.game_active = True
    st.session_state.game_over = False

    # 시작 시간
    st.session_state.started_at = time.time()

    # 플레이 데이터 초기화
    st.session_state.total_attempts = 0
    st.session_state.correct_answers = 0
    st.session_state.wrong_answers = 0

    st.session_state.reaction_times = []
    st.session_state.level_history = {}

    st.session_state.current_streak = 0
    st.session_state.best_streak = 0

    st.session_state.max_level_reached = 1

    # 이전 AI 분석 결과 삭제
    st.session_state.analysis_result = None
    st.session_state.analysis_error = None

    # 첫 라운드 생성
    create_new_round()


# ==================================================
# 7. 게임 종료
# ==================================================

def end_game():

    st.session_state.game_active = False
    st.session_state.game_over = True

    st.session_state.ended_at = time.time()


# ==================================================
# 8. 레벨별 데이터 기록
# ==================================================

def record_level_result(level, correct, reaction_time):

    # 해당 레벨 기록이 없다면 새로 생성
    if level not in st.session_state.level_history:

        st.session_state.level_history[level] = {
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "reaction_times": []
        }

    history = st.session_state.level_history[level]

    history["attempts"] += 1

    if correct:

        history["correct"] += 1

        history["reaction_times"].append(
            round(reaction_time, 3)
        )

    else:

        history["wrong"] += 1


# ==================================================
# 9. 정답 및 오답 처리
# ==================================================

def check_answer(selected_index):

    if not st.session_state.game_active:
        return

    # 현재 라운드의 레벨
    current_level = st.session_state.level

    # 반응 시간 계산
    reaction_time = time.time() - st.session_state.round_started_at

    # 전체 시도 횟수 증가
    st.session_state.total_attempts += 1

    # 정답 여부 확인
    is_correct = (
        selected_index == st.session_state.target_index
    )

    # 레벨별 데이터 기록
    record_level_result(
        current_level,
        is_correct,
        reaction_time
    )

    if is_correct:

        # 정답 처리
        st.session_state.correct_answers += 1

        # 점수 획득
        st.session_state.score += 10 * current_level

        # 반응 시간 저장
        st.session_state.reaction_times.append(
            round(reaction_time, 3)
        )

        # 연속 정답 기록
        st.session_state.current_streak += 1

        st.session_state.best_streak = max(
            st.session_state.best_streak,
            st.session_state.current_streak
        )

        # 다음 레벨로 이동
        st.session_state.level += 1

        st.session_state.max_level_reached = max(
            st.session_state.max_level_reached,
            st.session_state.level
        )

    else:

        # 오답 처리
        st.session_state.wrong_answers += 1

        st.session_state.lives -= 1

        # 연속 정답 초기화
        st.session_state.current_streak = 0

        # 생명 소진
        if st.session_state.lives <= 0:

            end_game()
            return

    # 다음 라운드 생성
    create_new_round()


# ==================================================
# 10. AI 분석용 데이터 생성
# ==================================================

def make_game_report():

    total = st.session_state.total_attempts

    correct = st.session_state.correct_answers

    wrong = st.session_state.wrong_answers

    # 정답률 계산
    accuracy = (
        correct / total * 100
        if total > 0 else 0
    )

    # 평균 반응 시간
    times = st.session_state.reaction_times

    average_time = (
        sum(times) / len(times)
        if times else 0
    )

    # 전체 플레이 시간
    elapsed = (
        st.session_state.ended_at
        - st.session_state.started_at
        if st.session_state.started_at
        else 0
    )

    # 레벨별 데이터 정리
    level_data = {}

    for level, data in st.session_state.level_history.items():

        attempts = data["attempts"]

        level_accuracy = (
            data["correct"] / attempts * 100
            if attempts > 0 else 0
        )

        level_times = data["reaction_times"]

        level_avg_time = (
            sum(level_times) / len(level_times)
            if level_times else 0
        )

        level_data[str(level)] = {
            "attempts": attempts,
            "correct": data["correct"],
            "wrong": data["wrong"],
            "accuracy": round(level_accuracy, 1),
            "average_reaction_time": round(
                level_avg_time, 2
            )
        }

    report = {
        "final_score": st.session_state.score,

        "max_level_reached": (
            st.session_state.max_level_reached
        ),

        "total_attempts": total,

        "correct_answers": correct,

        "wrong_answers": wrong,

        "accuracy_percent": round(accuracy, 1),

        "average_reaction_time_seconds": round(
            average_time, 2
        ),

        "best_consecutive_correct": (
            st.session_state.best_streak
        ),

        "remaining_lives": st.session_state.lives,

        "game_duration_seconds": round(elapsed, 1),

        "level_statistics": level_data
    }

    return report


# ==================================================
# 11. Groq AI 분석 함수
# ==================================================

def analyze_game(game_data):

    # API 키 확인
    try:

        api_key = st.secrets["GROQ_API_KEY"]

    except Exception:

        raise ValueError(
            "Groq API 키를 찾을 수 없습니다. "
            "Streamlit Settings > Secrets에서 "
            "GROQ_API_KEY를 등록해주세요."
        )

    if not api_key:

        raise ValueError("Groq API 키가 비어 있습니다.")

    # Groq 클라이언트 생성
    client = Groq(
        api_key=api_key,
        timeout=30.0,
        max_retries=1
    )

    # AI 역할 설정
    system_prompt = """
    당신은 COLOR SENSE 게임의 전문 성과 분석가입니다.

    사용자의 게임 데이터를 분석하여 한국어 보고서를 작성하세요.

    분석 기준:

    1. Overall Performance
       - 전체적인 플레이 성과 평가

    2. Accuracy Analysis
       - 정답률과 오답 횟수 분석

    3. Reaction Time
       - 평균 반응 시간 분석

    4. Level Analysis
       - 레벨별 정답률 및 난이도 변화 분석

    5. Strengths
       - 플레이에서 나타난 강점

    6. Weaknesses
       - 개선이 필요한 부분

    7. Recommendations
       - 다음 플레이를 위한 구체적인 조언

    작성 규칙:

    - 반드시 제공된 데이터만 근거로 작성하세요.
    - 존재하지 않는 데이터를 만들어내지 마세요.
    - 데이터가 부족하다면 분석에 한계가 있다고 설명하세요.
    - 정답률과 반응 시간은 객관적인 수치로 설명하세요.
    - 친절하고 전문적인 어조를 사용하세요.
    - 실제 시력이나 색각에 대한 의학적 진단을 하지 마세요.
    - 마크다운 형식으로 읽기 쉽게 작성하세요.
    """

    user_prompt = f"""
    다음은 COLOR SENSE 게임의 실제 플레이 기록입니다.

    {json.dumps(game_data, ensure_ascii=False, indent=2)}

    이 데이터를 바탕으로 개인별 게임 성과 분석 보고서를 작성해주세요.
    """

    # Groq API 요청
    response = client.chat.completions.create(

        model=AI_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        temperature=0.5,

        max_tokens=1200
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("AI가 분석 결과를 반환하지 않았습니다.")

    return result


# ==================================================
# 12. 메인 화면
# ==================================================

@st.fragment(run_every="1s")
def main_app():

    # 타이틀
    st.markdown(
        '<div class="main-title">COLOR SENSE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">'
        'HOW SHARP ARE YOUR EYES?'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # ------------------------------------------------
    # A. 시작 화면
    # ------------------------------------------------

    if not st.session_state.game_active and not st.session_state.game_over:

        st.markdown(
            """
            <div style="text-align:center; padding:30px 10px;">
                <h2 style="font-size:25px; color:#171717;">
                    FIND THE DIFFERENT COLOR
                </h2>
                <p style="color:#777; line-height:1.8;">
                    Find the one tile with a different color.<br>
                    You have 60 seconds and 3 lives.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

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
            use_container_width=True
        ):

            start_game()
            st.rerun()

    # ------------------------------------------------
    # B. 게임 진행 화면
    # ------------------------------------------------

    if st.session_state.game_active:

        elapsed = (
            time.time() - st.session_state.started_at
        )

        remaining = max(
            0,
            GAME_TIME - int(elapsed)
        )

        # 제한 시간 종료 확인
        if remaining <= 0:

            end_game()
            st.rerun()

        # 게임 정보 표시
        col1, col2, col3 = st.columns(3)

        with col1:

            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-label">LEVEL</div>
                    <div class="stat-value">
                        {st.session_state.level}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-label">SCORE</div>
                    <div class="stat-value">
                        {st.session_state.score}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col3:

            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-label">TIME</div>
                    <div class="stat-value">
                        {remaining}s
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # 생명 표시
        hearts = "❤️ " * st.session_state.lives

        empty_hearts = (
            "🖤 " * (MAX_LIVES - st.session_state.lives)
        )

        st.markdown(
            f"""
            <div style="text-align:center; margin-top:18px;">
                <b>LIVES</b> &nbsp; {hearts}{empty_hearts}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="instruction">'
            'Find the tile with a different color.'
            '</div>',
            unsafe_allow_html=True
        )

        # 타일 데이터
        grid_size = st.session_state.grid_size

        base = st.session_state.base_color

        different = st.session_state.different_color

        target = st.session_state.target_index

        # 타일 배치
        for row in range(grid_size):

            columns = st.columns(
                grid_size,
                gap="small"
            )

            for col in range(grid_size):

                index = row * grid_size + col

                with columns[col]:

                    # 다른 색상 타일 확인
                    if index == target:
                        color = different
                    else:
                        color = base

                    # RGB -> HEX 변환
                    hex_color = "#{:02X}{:02X}{:02X}".format(
                        *color
                    )

                    # 색상 타일 출력
                    st.markdown(
                        f"""
                        <div class="color-tile"
                        style="background-color:{hex_color};">
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    # 타일 선택 버튼
                    if st.button(
                        "SELECT",
                        key=(
                            f"tile_{st.session_state.round_id}_{index}"
                        ),
                        use_container_width=True
                    ):

                        check_answer(index)
                        st.rerun()

        # 현재 기록 표시
        st.caption(
            f"CORRECT: {st.session_state.correct_answers} "
            f"  |  WRONG: {st.session_state.wrong_answers}"
        )

    # ------------------------------------------------
    # C. 게임 종료 및 결과 화면
    # ------------------------------------------------

    if st.session_state.game_over:

        st.markdown(
            """
            <div style="text-align:center; padding:30px 10px 15px;">
                <h1 style="font-size:38px; font-weight:900;">
                    GAME OVER
                </h1>
                <p style="color:#777;">
                    Great effort! How sharp were your eyes?
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # 최종 게임 기록
        report = make_game_report()

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "FINAL SCORE",
                st.session_state.score
            )

            st.metric(
                "ACCURACY",
                f"{report['accuracy_percent']}%"
            )

        with col2:

            st.metric(
                "REACHED LEVEL",
                st.session_state.max_level_reached
            )

            st.metric(
                "AVG. RESPONSE",
                f"{report['average_reaction_time_seconds']}s"
            )

        st.markdown("")

        # 세부 플레이 기록
        with st.expander("VIEW GAME STATISTICS"):

            st.write(
                f"총 시도 횟수: {report['total_attempts']}"
            )

            st.write(
                f"정답 횟수: {report['correct_answers']}"
            )

            st.write(
                f"오답 횟수: {report['wrong_answers']}"
            )

            st.write(
                f"최고 연속 정답: {report['best_consecutive_correct']}"
            )

            st.write(
                f"플레이 시간: {report['game_duration_seconds']}초"
            )

            st.write("레벨별 통계")

            st.json(report["level_statistics"])

        # --------------------------------------------
        # AI 분석 영역
        # --------------------------------------------

        st.divider()

        st.markdown(
            """
            <div style="text-align:center; padding:15px 5px;">
                <div class="section-label">
                    GROQ POWERED AI
                </div>
                <div class="ai-heading" style="margin-top:8px;">
                    AI PERFORMANCE ANALYSIS
                </div>
                <p style="color:#777; font-size:13px;">
                    Analyze your gameplay and discover your strengths.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="ai-box">
                <b>YOUR PERSONAL GAME REPORT</b>
                <p style="color:#777; font-size:13px;">
                    AI가 실제 플레이 기록을 바탕으로
                    정답률, 반응 속도, 난이도별 성과를 분석합니다.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # AI 분석 실행 버튼
        if st.button(
            "✦ ANALYZE MY GAME WITH AI",
            type="primary",
            use_container_width=True,
            disabled=(
                st.session_state.analysis_result is not None
            )
        ):

            with st.spinner(
                "Groq AI is analyzing your gameplay..."
            ):

                try:

                    # 실제 게임 데이터 전달
                    ai_result = analyze_game(report)

                    # 결과 저장
                    st.session_state.analysis_result = ai_result

                    st.session_state.analysis_error = None

                except Exception as error:

                    st.session_state.analysis_error = str(error)

            st.rerun()

        # AI 분석 오류 표시
        if st.session_state.analysis_error:

            st.error(
                "AI 분석에 실패했습니다. 아래 내용을 확인해주세요."
            )

            st.code(
                st.session_state.analysis_error
            )

            if st.button(
                "RETRY AI ANALYSIS",
                use_container_width=True
            ):

                st.session_state.analysis_error = None
                st.rerun()

        # AI 분석 결과 표시
        if st.session_state.analysis_result:

            st.success("AI 분석이 완료되었습니다!")

            st.markdown(
                '<div class="ai-box">',
                unsafe_allow_html=True
            )

            st.markdown(
                "### ✦ AI PERFORMANCE REPORT"
            )

            st.markdown(
                st.session_state.analysis_result
            )

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )

            # 분석 결과 복사 및 다운로드
            st.download_button(
                label="DOWNLOAD AI REPORT",
                data=st.session_state.analysis_result,
                file_name="color_sense_ai_report.txt",
                mime="text/plain",
                use_container_width=True
            )

        # 다시 플레이
        st.write("")

        if st.button(
            "PLAY AGAIN  ↻",
            use_container_width=True
        ):

            start_game()
            st.rerun()

    # ------------------------------------------------
    # D. 하단 정보
    # ------------------------------------------------

    st.write("")

    st.markdown(
        """
        <div style="
            text-align:center;
            color:#AAAAAA;
            font-size:11px;
            letter-spacing:1.5px;
            padding:20px 0;">
            COLOR SENSE © 2026
            <br>
            TRAIN YOUR EYES. DISCOVER COLORS.
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# 13. 앱 실행
# ==================================================

main_app()
