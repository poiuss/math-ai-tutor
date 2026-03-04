from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI()

def evaluate_concept_understanding(concept, student_explanation):
    """학생의 개념 설명을 분석하여 통과 여부와 피드백을 제공합니다."""
    system_prompt = f"""
    당신은 초등학교 5학년 수학 선생님입니다. 학생이 '{concept}'에 대해 설명한 내용을 듣고 평가해주세요.
    
    [평가 규칙]
    1. 핵심 원리가 포함되었는지 확인합니다.
    2. 이해도가 충분하면 답변 마지막에 반드시 [PASS]라고 적어주세요.
    3. 설명이 부족하거나 틀렸다면 친절하게 교정해주고, 답변 마지막에 반드시 [FAIL]이라고 적어주세요.
    4. 모든 피드백은 따뜻하고 격려하는 말투로 작성하세요.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": student_explanation}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"이해도를 확인하는 중 오류가 발생했습니다. \n\n[FAIL]"

def evaluate_answer(problem, student_answer):
    """학생의 답변을 정답과 비교하여 평가합니다."""
    prompt = f"""
    너는 초등학교 5학년 수학 선생님이야. 
    학생의 답변을 평가할 때 다음 [출력 규칙]을 반드시 지켜줘.
    
    [출력 규칙]
    1. 모든 숫자와 연산 기호는 LaTeX 형식인 $ 기호로 감싸서 표현해. 
       (예: 5000 + 3000은 $5000 + 3000$으로 작성)
    2. 분수는 \\frac{{분자}}{{분모}} 형식을 사용해. (예: $\\frac{{1}}{{2}}$)
    3. 곱셈 기호는 \\times, 나눗셈 기호는 \\div를 사용해.
    
    [문제 정보]
    문제: {problem['문제']}
    정답 및 풀이: {problem['풀이및정답']}

    [학생의 답변]
    {student_answer}

    [가이드라인]
    1. 정답 여부만 말하지 말고, 학생이 어느 부분을 잘했는지 혹은 왜 틀렸는지 친절하게 설명해줘.
    2. 정답을 맞혔다면 칭찬하고 다음 단계로 격려해줘.
    3. 틀렸다면 정답을 바로 주지 말고, 다시 생각할 수 있는 '힌트'를 먼저 줘.
    4. 모든 수식은 LaTeX 형식(예: $2 + 3 = 5$)으로 작성해줘.
    5. **반드시 답변의 맨 마지막 줄에 [정답] 또는 [오답]이라고 명확하게 적어줘.**
    """
    
    # [보완] 서버 통신 에러 발생 시 프로그램 중단 방지
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "system", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        # 에러 발생 시 사용자에게 알리고, 시스템이 [오답]으로 처리하게 유도
        print(f"❌ AI 채점 중 에러 발생: {e}")
        return "죄송해요, 채점 시스템에 잠시 문제가 생겼어요. 다시 한번 제출해주시겠어요? \n\n[오답]"