
import streamlit as st
from groq import Groq

def analyze_game(game_data):

    # Groq API 키 불러오기
    client = Groq(
        api_key=st.secrets["GROQ_API_KEY"]
    )

    # AI에게 전달할 분석 지침
    system_prompt = """
    당신은 COLOR SENSE 게임의 성과 분석 전문가입니다.

    사용자의 게임 기록을 분석하고 한국어로 보고서를 작성하세요.

    다음 항목을 포함하세요.

    1. 종합적인 플레이 평가
    2. 정답률 분석
    3. 반응 속도 분석
    4. 게임에서 나타난 강점
    5. 개선이 필요한 부분
    6. 다음 게임을 위한 조언

    반드시 제공된 데이터만 근거로 분석하세요.
    실제 색각이나 시력에 대한 의학적 진단은 하지 마세요.
    친절하고 객관적인 어조를 사용하세요.
    """

    # 게임 기록을 AI에 전달
    user_prompt = f"""
    다음은 사용자의 COLOR SENSE 게임 기록입니다.

    {game_data}

    위 데이터를 바탕으로 분석 보고서를 작성해주세요.
    """

    # Groq API 호출
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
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
        max_tokens=1000
    )

    # AI 분석 결과 반환
    return response.choices[0].message.content
