
import streamlit as st
import random
import time
import json
from groq import Groq


# ============================================================
# 1. 기본 설정
# ============================================================

st.set_page_config(
    page_title="COLOR SENSE",
    page_icon="🎨",
    layout="centered"
)

GAME_TIME = 60
MAX_LIVES = 3

# 현재 GitHub 프로젝트에서 사용하는 Groq 모델
AI_MODEL = "openai/gpt-oss-20b"


# ============================================================
# 2. 디자인 CSS
# ============================================================

st.markdown("""
<style>

@import url(
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap'
);

/* 전체 페이지 */

.stApp {
    background-color: #F7F7F5;
    font-family: 'Inter', sans-serif;
    color: #333333;
}

/* 일반 텍스트 */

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

/* 서브 타이틀 */

.sub-title {
    text-align: center;
    color: #777777;
    font-size: 13px;
    letter-spacing: 2px;
    margin-bottom: 35px;
}

/* 통계 카드 */

.stat-card {
    background: #FFFFFF;
    padding: 15px 5px;
    border: 1px solid #E5E5E5;
    border-radius: 12px;
    text-align: center;
}

.stat-label {
    color: #777777;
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

/* 게임 안내 */

.instruction {
    text-align: center;
    color: #444444;
    font-size: 15px;
    margin: 25px 0 20px 0;
}

/* AI 분석 영역 */

.section-label {
    color: #666666;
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
    color: #222222;
    font-size: 19px;
    font-weight: 800;
}

/* ========================================================
   3. 버튼 기본 디자인
======================================================== */

/* 일반 버튼과 다운로드 버튼 */

div.stButton > button,
div.stDownloadButton > button {
    background-color: #171717 !important;
    color: #FFFFFF !important;
    border: 1px solid #171717 !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    min-height: 42px;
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

/* 호버 */

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background-color: #333333 !important;
    color: #FFFFFF !important;
    border-color: #333333 !important;
}

/* 클릭 */

div.stButton > button:active,
div.stDownloadButton > button:active {
    background-color: #444444 !important;
    color: #FFFFFF !important;
}

/* 비활성화 */

div.stButton > button:disabled,
div.stDownloadButton > button:disabled {
    background-color: #777777 !important;
    color: #FFFFFF !important;
    opacity: 0.7 !important;
}

/* ========================================================
   4. COLOR SENSE 로고 홈 버튼
======================================================== */

div.st-key-header_home_button {
    display: flex;
    justify-content: center;
}

div.st-key-header_home_button button {
    background: transparent !important;
    border: none !important;
    color: #171717 !important;
    font-size: 52px !important;
    font-weight: 900 !important;
    letter-spacing: -3px !important;
    padding: 0 !important;
    min-height: 70px !important;
    width: auto !important;
    box-shadow: none !important;
}

div.st-key-header_home_button button p {
    color: #171717 !important;
    font-weight: 900 !important;
}

div.st-key-header_home_button button:hover {
    background: transparent !important;
    color: #555555 !important;
    border: none !important;
}

div.st-key-header_home_button button:hover p {
    color: #555555 !important;
}

/* ========================================================
   5. 기타 텍스트 가독성
======================================================== */

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #666666 !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #171717 !important;
}

.streamlit-expanderHeader,
.streamlit-expanderHeader p {
    color: #333333 !important;
    font-weight: 600 !important;
}

.stCaption,
.stCaption p {
    color: #666666 !important;
}

/* 페이지 하단 */

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

header {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 6. 게임 데이터 초기화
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

    "base_color": (100, 150, 180),
    "different_color": (130, 150, 180),

    "target_index": 0,
    "grid_size": 3,
    "round_id": 0,

    # 게임 통계
    "total_attempts": 0,
    "correct_answers": 0,
    "wrong_answers": 0,

    # 모든 응답의 반응 시간
    "reaction_times": [],

    # 레벨별 기록
    "level_history": {},

    # 연속 정답
    "current_streak": 0,
    "best_streak": 0,

    "max_level_reached": 1,

    # AI 결과
    "analysis_result": None,
    "analysis_error": None
}

for key, value in DEFAULTS.items():

    if key not in st.session_state:

        if isinstance(value, (list, dict)):
            st.session_state[key] = value.copy()
        else:
            st.session_state[key] = value


# ============================================================
# 7. 홈 화면 이동
# ============================================================

def go_home():

    st.session_state.game_active = False
    st.session_state.game_over = False

    st.session_state.analysis_result = None
    st.session_state.analysis_error = None


# ============================================================
# 8. 난이도 설정
# ============================================================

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

    # 레벨이 높아질수록 색상 차이가 줄어듦

    return max(
        5,
        round(38 - level * 1.8)
    )


# ============================================================
# 9. 새로운 라운드 생성
# ============================================================

def create_new_round():

    level = st.session_state.level

    grid_size = get_grid_size(level)

    total_tiles = grid_size * grid_size

    # 기본 RGB 색상 생성

    base_color = (
        random.randint(80, 170),
        random.randint(80, 170),
        random.randint(80, 170)
    )

    # 난이도에 따른 색상 차이

    difference = get_color_difference(level)

    different_color = list(base_color)

    # RGB 중 하나를 무작위 선택

    channel = random.randint(0, 2)

    direction = random.choice([-1, 1])

    different_color[channel] += (
        difference * direction
    )

    different_color = tuple(different_color)

    # 다른 색상 위치 선택

    target_index = random.randint(
        0,
        total_tiles - 1
    )

    # 게임 상태 저장

    st.session_state.base_color = base_color

    st.session_state.different_color = different_color

    st.session_state.target_index = target_index

    st.session_state.grid_size = grid_size

    # 반응 시간 측정 시작

    st.session_state.round_started_at = time.time()

    st.session_state.round_id += 1


# ============================================================
# 10. 게임 시작
# ============================================================

def start_game():

    st.session_state.score = 0

    st.session_state.level = 1

    st.session_state.lives = MAX_LIVES

    st.session_state.game_active = True

    st.session_state.game_over = False

    st.session_state.started_at = time.time()

    st.session_state.ended_at = None

    # 플레이 기록 초기화

    st.session_state.total_attempts = 0

    st.session_state.correct_answers = 0

    st.session_state.wrong_answers = 0

    st.session_state.reaction_times = []

    st.session_state.level_history = {}

    st.session_state.current_streak = 0

    st.session_state.best_streak = 0

    st.session_state.max_level_reached = 1

    # 이전 AI 분석 결과 초기화

    st.session_state.analysis_result = None

    st.session_state.analysis_error = None

    # 첫 라운드 생성

    create_new_round()


# ============================================================
# 11. 게임 종료
# ============================================================

def end_game():

    st.session_state.game_active = False

    st.session_state.game_over = True

    st.session_state.ended_at = time.time()


# ============================================================
# 12. 레벨별 게임 데이터 기록
# ============================================================

def record_level_result(level, correct, reaction_time):

    if level not in st.session_state.level_history:

        st.session_state.level_history[level] = {
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "reaction_times": []
        }

    history = st.session_state.level_history[level]

    history["attempts"] += 1

    # 모든 응답의 반응 시간을 기록

    history["reaction_times"].append(
        round(reaction_time, 3)
    )

    if correct:

        history["correct"] += 1

    else:

        history["wrong"] += 1


# ============================================================
# 13. 정답 및 오답 처리
# ============================================================

def check_answer(selected_index):

    if not st.session_state.game_active:
        return

    current_level = st.session_state.level

    # 반응 시간 측정

    reaction_time = (
        time.time()
        - st.session_state.round_started_at
    )

    st.session_state.total_attempts += 1

    # 정답 확인

    is_correct = (
        selected_index
        == st.session_state.target_index
    )

    # 전체 반응 시간 기록

    st.session_state.reaction_times.append(
        round(reaction_time, 3)
    )

    # 레벨별 기록

    record_level_result(
        current_level,
        is_correct,
        reaction_time
    )

    if is_correct:

        # 정답 횟수 증가

        st.session_state.correct_answers += 1

        # 점수 증가

        st.session_state.score += (
            10 * current_level
        )

        # 연속 정답

        st.session_state.current_streak += 1

        st.session_state.best_streak = max(
            st.session_state.best_streak,
            st.session_state.current_streak
        )

        # 다음 레벨

        st.session_state.level += 1

        st.session_state.max_level_reached = max(
            st.session_state.max_level_reached,
            st.session_state.level
        )

    else:

        # 오답 처리

        st.session_state.wrong_answers += 1

        st.session_state.lives -= 1

        st.session_state.current_streak = 0

        # 생명 소진 시 종료

        if st.session_state.lives <= 0:

            end_game()

            return

    # 다음 라운드 생성

    create_new_round()


# ============================================================
# 14. 게임 결과 데이터 생성
# ============================================================

def make_game_report():

    total = st.session_state.total_attempts

    correct = st.session_state.correct_answers

    wrong = st.session_state.wrong_answers

    # 정답률

    accuracy = (
        correct / total * 100
        if total > 0 else 0
    )

    # 평균 반응 시간
    # 정답과 오답을 모두 포함

    times = st.session_state.reaction_times

    average_time = (
        sum(times) / len(times)
        if times else 0
    )

    # 플레이 시간

    elapsed = (
        st.session_state.ended_at
        - st.session_state.started_at
        if st.session_state.started_at
        else 0
    )

    # 레벨별 통계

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

    return {
        "final_score": st.session_state.score,

        "max_level_reached": (
            st.session_state.max_level_reached
        ),

        "total_attempts": total,

        "correct_answers": correct,

        "wrong_answers": wrong,

        "accuracy_percent": round(
            accuracy, 1
        ),

        "average_reaction_time_seconds": round(
            average_time, 2
        ),

        "best_consecutive_correct": (
            st.session_state.best_streak
        ),

        "remaining_lives": st.session_state.lives,

        "game_duration_seconds": round(
            elapsed, 1
        ),

        "level_statistics": level_data
    }


# ============================================================
# 15. Groq AI 분석 기능
# ============================================================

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

        raise ValueError(
            "Groq API 키가 비어 있습니다."
        )

    # Groq 연결

    client = Groq(
        api_key=api_key,
        timeout=45.0,
        max_retries=1
    )

    # AI 분석 지침

    system_prompt = """
당신은 COLOR SENSE 게임의 전문 성과 분석가입니다.

사용자가 플레이한 실제 게임 데이터를 분석하고
한국어로 개인별 분석 보고서를 작성하세요.

다음 항목을 반드시 포함하세요.

1. 종합 플레이 평가
   - 전체적인 게임 성과

2. 정답률 분석
   - 전체 정답률과 오답 횟수

3. 반응 속도 분석
   - 평균 반응 시간

4. 난이도별 분석
   - 레벨별 정답률과 반응 시간
   - 난이도가 높아질 때 나타나는 변화

5. 플레이 강점
   - 데이터에서 확인할 수 있는 강점

6. 개선할 점
   - 상대적으로 부족했던 부분

7. 다음 플레이를 위한 조언
   - 실천할 수 있는 구체적인 방법

작성 규칙:

- 반드시 제공된 데이터만 근거로 분석하세요.
- 수치를 임의로 만들어내지 마세요.
- 데이터가 부족하면 그 사실을 설명하세요.
- 객관적이고 친절한 어조를 사용하세요.
- 가독성 있는 Markdown 형식으로 작성하세요.
- 사용자의 실제 시력이나 색각에 대한
  의학적 진단은 하지 마세요.
"""

    user_prompt = f"""
다음은 사용자의 COLOR SENSE 게임 기록입니다.

{json.dumps(game_data, ensure_ascii=False, indent=2)}

위 데이터를 바탕으로 개인별 게임 분석 보고서를 작성해주세요.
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

        max_tokens=1500
    )

    result = response.choices[0].message.content

    if not result:

        raise ValueError(
            "AI가 분석 결과를 반환하지 않았습니다."
        )

    return result


# ============================================================
# 16. 메인 화면
# ============================================================

@st.fragment(run_every="1s")
def main_app():

    # --------------------------------------------------------
    # COLOR SENSE 로고
    # --------------------------------------------------------

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.button(
            "COLOR SENSE",
            key="header_home_button",
            on_click=go_home
        )

    st.markdown(
        """
        <div class="sub-title">
            HOW SHARP ARE YOUR EYES?
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # ========================================================
    # A. 시작 화면
    # ========================================================

    if (
        not st.session_state.game_active
        and not st.session_state.game_over
    ):

        st.markdown(
            """
            <div style="
                text-align:center;
                padding:30px 10px;
            ">
                <h2 style="
                    font-size:25px;
                    color:#171717;
                    font-weight:800;
                ">
                    FIND THE DIFFERENT COLOR
                </h2>

                <p style="
                    color:#666666;
                    line-height:1.8;
                    font-size:16px;
                ">
                    Find the one tile with a different color.
                    <br>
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

    # ========================================================
    # B. 게임 진행 화면
    # ========================================================

    if st.session_state.game_active:

        # 남은 시간 계산

        elapsed = (
            time.time()
            - st.session_state.started_at
        )

        remaining = max(
            0,
            GAME_TIME - int(elapsed)
        )

        # 시간 종료

        if remaining <= 0:

            end_game()

            st.rerun()

        # ----------------------------------------------------
        # 게임 상태 표시
        # ----------------------------------------------------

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

        hearts = (
            "❤️ " * st.session_state.lives
        )

        empty_hearts = (
            "🖤 " * (
                MAX_LIVES - st.session_state.lives
            )
        )

        st.markdown(
            f"""
            <div style="
                text-align:center;
                margin-top:18px;
                color:#444444;
            ">
                <b>LIVES</b>
                &nbsp;
                {hearts}{empty_hearts}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="instruction">
                Find the tile with a different color.
            </div>
            """,
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # 컬러 타일 생성
        # ----------------------------------------------------

        grid_size = st.session_state.grid_size

        base = st.session_state.base_color

        different = st.session_state.different_color

        target = st.session_state.target_index

        # 행 단위 배치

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

                    # RGB를 HEX로 변환

                    hex_color = "#{:02X}{:02X}{:02X}".format(
                        *color
                    )

                    # 버튼 고유 키

                    button_key = (
                        f"tile_{st.session_state.round_id}_{index}"
                    )

                    # 각 버튼에 색상 적용
                    # SELECT 글자 없이 블록 자체를 버튼으로 사용

                    st.markdown(
                        f"""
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
                        """,
                        unsafe_allow_html=True
                    )

                    # 컬러블록 자체를 클릭 버튼으로 사용

                    if st.button(
                        f"Tile {index + 1}",
                        key=button_key,
                        use_container_width=True
                    ):

                        check_answer(index)

                        st.rerun()

        # ----------------------------------------------------
        # 현재 게임 기록
        # ----------------------------------------------------

        st.caption(
            f"CORRECT: {st.session_state.correct_answers}"
            f"  |  WRONG: {st.session_state.wrong_answers}"
        )

    # ========================================================
    # C. 게임 종료 화면
    # ========================================================

    if st.session_state.game_over:

        st.markdown(
            """
            <div style="
                text-align:center;
                padding:30px 10px 15px;
            ">

                <h1 style="
                    font-size:38px;
                    font-weight:900;
                    color:#333333;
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
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # 최종 게임 기록

        report = make_game_report()

        # 결과 통계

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

        st.write("")

        # ----------------------------------------------------
        # 세부 게임 기록
        # ----------------------------------------------------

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

            st.json(
                report["level_statistics"]
            )

        # ----------------------------------------------------
        # AI 분석 영역
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            """
            <div style="
                text-align:center;
                padding:15px 5px;
            ">

                <div class="section-label">
                    GROQ POWERED AI
                </div>

                <div class="ai-heading" style="margin-top:8px;">
                    AI PERFORMANCE ANALYSIS
                </div>

                <p style="
                    color:#666666;
                    font-size:13px;
                ">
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

                <p style="
                    color:#555555;
                    font-size:13px;
                ">
                    AI가 실제 플레이 기록을 바탕으로
                    정답률, 반응 속도, 난이도별 성과를 분석합니다.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # AI 분석 실행
        # ----------------------------------------------------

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

                    # 실제 게임 기록 전달

                    ai_result = analyze_game(report)

                    # 결과 저장

                    st.session_state.analysis_result = ai_result

                    st.session_state.analysis_error = None

                except Exception as error:

                    st.session_state.analysis_error = str(error)

            st.rerun()

        # ----------------------------------------------------
        # AI 오류 안내
        # ----------------------------------------------------

        if st.session_state.analysis_error:

            st.error(
                "AI 분석에 실패했습니다. 오류 내용을 확인해주세요."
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

        # ----------------------------------------------------
        # AI 분석 결과 출력
        # ----------------------------------------------------

        if st.session_state.analysis_result:

            st.success(
                "AI 분석이 완료되었습니다!"
            )

            with st.container(border=True):

                st.markdown(
                    "### ✦ AI PERFORMANCE REPORT"
                )

                st.markdown(
                    st.session_state.analysis_result
                )

            # 보고서 다운로드

            st.download_button(
                label="DOWNLOAD AI REPORT",

                data=st.session_state.analysis_result,

                file_name="color_sense_ai_report.txt",

                mime="text/plain",

                use_container_width=True
            )

        # ----------------------------------------------------
        # 다시 플레이
        # ----------------------------------------------------

        st.write("")

        if st.button(
            "PLAY AGAIN  ↻",
            use_container_width=True
        ):

            start_game()

            st.rerun()

    # ========================================================
    # D. 하단 정보
    # ========================================================

    st.write("")

    st.markdown(
        """
        <div style="
            text-align:center;
            color:#777777;
            font-size:11px;
            letter-spacing:1.5px;
            padding:20px 0;
        ">

            COLOR SENSE © 2026

            <br>

            TRAIN YOUR EYES. DISCOVER COLORS.

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 17. 앱 실행
# ============================================================

main_app()
