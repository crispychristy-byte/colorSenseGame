
import streamlit as st
import random
import time

# ==========================================
# 1. 기본 페이지 설정
# ==========================================

st.set_page_config(
    page_title="COLOR SENSE",
    page_icon="🎨",
    layout="centered"
)

# ==========================================
# 2. 디자인 CSS 설정
# ==========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    .stApp {
        background-color: #F7F7F5;
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, p, div {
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
        color: #777777;
        font-size: 14px;
        letter-spacing: 2px;
        margin-bottom: 35px;
    }

    .stat-card {
        background: #FFFFFF;
        padding: 17px;
        border: 1px solid #E5E5E5;
        border-radius: 12px;
        text-align: center;
    }

    .stat-label {
        color: #888888;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
    }

    .stat-value {
        color: #171717;
        font-size: 27px;
        font-weight: 800;
        margin-top: 5px;
    }

    .color-tile {
        width: 100%;
        aspect-ratio: 1 / 1;
        border-radius: 8px;
        margin-bottom: 5px;
        border: 1px solid rgba(0,0,0,0.04);
    }

    .instruction {
        text-align: center;
        color: #555555;
        font-size: 15px;
        margin: 25px 0 20px 0;
    }

    .result-box {
        background: white;
        border: 1px solid #E5E5E5;
        border-radius: 16px;
        padding: 28px;
        text-align: center;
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

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 게임 기본 설정
# ==========================================

GAME_TIME = 60
MAX_LIVES = 3

# 게임에 필요한 변수 초기화
if "game_active" not in st.session_state:
    st.session_state.game_active = False

if "game_over" not in st.session_state:
    st.session_state.game_over = False

if "score" not in st.session_state:
    st.session_state.score = 0

if "level" not in st.session_state:
    st.session_state.level = 1

if "lives" not in st.session_state:
    st.session_state.lives = MAX_LIVES

if "started_at" not in st.session_state:
    st.session_state.started_at = 0

if "target_index" not in st.session_state:
    st.session_state.target_index = 0

if "base_color" not in st.session_state:
    st.session_state.base_color = (100, 150, 180)

if "round_id" not in st.session_state:
    st.session_state.round_id = 0


# ==========================================
# 4. 난이도 설정
# ==========================================

def get_grid_size(level):
    """
    레벨에 따라 타일의 가로, 세로 개수를 결정합니다.
    """

    if level <= 2:
        return 3

    elif level <= 5:
        return 4

    elif level <= 8:
        return 5

    else:
        return 6


def get_color_difference(level):
    """
    레벨이 올라갈수록 색상 차이를 줄입니다.
    """

    return max(5, 42 - (level * 2))


# ==========================================
# 5. 새로운 라운드 생성
# ==========================================

def create_new_round():

    level = st.session_state.level

    # 타일 개수 결정
    grid_size = get_grid_size(level)

    # 전체 타일 개수
    total_tiles = grid_size * grid_size

    # 기본 색상 생성
    base_color = (
        random.randint(60, 190),
        random.randint(60, 190),
        random.randint(60, 190)
    )

    # 색상 차이 결정
    difference = get_color_difference(level)

    # 다른 색상 타일의 색상 생성
    different_color = list(base_color)

    # RGB 중 하나를 무작위 선택
    channel = random.randint(0, 2)

    # 색상을 밝게 또는 어둡게 변경
    direction = random.choice([-1, 1])

    different_color[channel] = max(
        0,
        min(255, different_color[channel] + difference * direction)
    )

    different_color = tuple(different_color)

    # 다른 색상이 들어갈 위치 선택
    target_index = random.randint(0, total_tiles - 1)

    # 게임 상태에 저장
    st.session_state.base_color = base_color
    st.session_state.different_color = different_color
    st.session_state.target_index = target_index
    st.session_state.grid_size = grid_size

    # 라운드 식별 번호 증가
    st.session_state.round_id += 1


# ==========================================
# 6. 게임 시작 및 초기화
# ==========================================

def start_game():

    st.session_state.score = 0
    st.session_state.level = 1
    st.session_state.lives = MAX_LIVES

    st.session_state.game_active = True
    st.session_state.game_over = False

    # 시작 시간 기록
    st.session_state.started_at = time.time()

    # 첫 번째 라운드 생성
    create_new_round()


def end_game():

    st.session_state.game_active = False
    st.session_state.game_over = True


# ==========================================
# 7. 정답 및 오답 처리
# ==========================================

def check_answer(selected_index):

    if selected_index == st.session_state.target_index:

        # 정답이면 점수 획득
        st.session_state.score += 10 * st.session_state.level

        # 레벨 상승
        st.session_state.level += 1

    else:

        # 오답이면 생명 감소
        st.session_state.lives -= 1

        # 생명이 모두 소진되면 게임 종료
        if st.session_state.lives <= 0:
            end_game()
            return

    # 다음 라운드 생성
    create_new_round()


# ==========================================
# 8. 메인 화면
# ==========================================

st.markdown(
    '<div class="main-title">COLOR SENSE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">HOW SHARP ARE YOUR EYES?</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# 9. 게임 시작 화면
# ==========================================

if not st.session_state.game_active and not st.session_state.game_over:

    st.markdown(
        """
        <div style="text-align:center; padding:35px 10px;">
            <h2 style="font-size:26px; color:#171717;">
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
    - 레벨이 올라갈수록 색상 차이가 줄어듭니다.
    - 오답을 3번 선택하면 게임이 종료됩니다.
    - 제한 시간은 60초입니다.
    """)

    st.write("")

    if st.button("START GAME  →", type="primary", use_container_width=True):
        start_game()
        st.rerun()


# ==========================================
# 10. 실제 게임 화면
# ==========================================

elif st.session_state.game_active:

    # 남은 시간 계산
    elapsed_time = time.time() - st.session_state.started_at
    remaining_time = max(0, GAME_TIME - int(elapsed_time))

    # 제한 시간이 종료되었는지 확인
    if remaining_time <= 0:

        end_game()
        st.rerun()

    # 게임 정보 표시
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">LEVEL</div>
                <div class="stat-value">{st.session_state.level}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">SCORE</div>
                <div class="stat-value">{st.session_state.score}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">TIME</div>
                <div class="stat-value">{remaining_time}s</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # 생명 표시
    hearts = "❤️ " * st.session_state.lives
    empty_hearts = "🖤 " * (MAX_LIVES - st.session_state.lives)

    st.markdown(
        f"<div style='text-align:center; margin-top:18px;'>"
        f"<b>LIVES</b> &nbsp; {hearts}{empty_hearts}</div>",
        unsafe_allow_html=True
    )

    # 안내 문구
    st.markdown(
        '<div class="instruction">'
        'Find the tile with a different color.'
        '</div>',
        unsafe_allow_html=True
    )

    # 현재 라운드의 타일 설정
    grid_size = st.session_state.grid_size
    total_tiles = grid_size * grid_size

    base = st.session_state.base_color
    different = st.session_state.different_color
    target = st.session_state.target_index

    # 모든 타일의 위치를 순서대로 배치
    for row in range(grid_size):

        columns = st.columns(grid_size, gap="small")

        for col in range(grid_size):

            index = row * grid_size + col

            with columns[col]:

                # 정답 타일이면 다른 색상 적용
                if index == target:
                    color = different
                else:
                    color = base

                # RGB를 HEX 색상 코드로 변환
                hex_color = "#{:02X}{:02X}{:02X}".format(*color)

                # 컬러 타일 출력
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
                    key=f"tile_{st.session_state.round_id}_{index}",
                    use_container_width=True
                ):

                    check_answer(index)

                    # 상태 변경 후 화면 새로고침
                    st.rerun()

    # 남은 시간 실시간 업데이트
    timer_placeholder = st.empty()

    while st.session_state.game_active:

        elapsed_time = time.time() - st.session_state.started_at

        remaining_time = max(
            0,
            GAME_TIME - int(elapsed_time)
        )

        if remaining_time <= 0:

            end_game()
            st.rerun()

        timer_placeholder.markdown(
            f"""
            <div style="
                text-align:center;
                font-size:15px;
                font-weight:800;
                margin-top:15px;
                color:#171717;">
                TIME REMAINING : {remaining_time} SECONDS
            </div>
            """,
            unsafe_allow_html=True
        )

        # 0.2초마다 시간 갱신
        time.sleep(0.2)


# ==========================================
# 11. 게임 종료 화면
# ==========================================

elif st.session_state.game_over:

    st.markdown(
        """
        <div style="text-align:center; padding:35px 10px 15px;">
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

    st.markdown(
        f"""
        <div class="result-box">
            <div class="stat-label">FINAL SCORE</div>
            <div style="
                font-size:58px;
                font-weight:900;
                color:#171717;
                margin:10px 0;">
                {st.session_state.score}
            </div>
            <hr style="border:0; border-top:1px solid #eee;">
            <div style="display:flex; justify-content:space-around;">
                <div>
                    <div class="stat-label">REACHED LEVEL</div>
                    <div class="stat-value">
                        {st.session_state.level}
                    </div>
                </div>
                <div>
                    <div class="stat-label">REMAINING LIVES</div>
                    <div class="stat-value">
                        {st.session_state.lives}
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    # 재도전 버튼
    if st.button(
        "PLAY AGAIN  ↻",
        type="primary",
        use_container_width=True
    ):

        start_game()
        st.rerun()


# ==========================================
# 12. 하단 정보
# ==========================================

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
