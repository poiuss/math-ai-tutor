import os
import hashlib
from openai import OpenAI
from dotenv import load_dotenv
from app.utils.rag_helper import search_problems

load_dotenv()
client = OpenAI()

# --- [1] 음성 생성 및 캐싱 (기존 유지) ---
def generate_speech_with_cache(text):
    """설명 텍스트를 음성으로 변환하되, 이미 생성된 파일이 있으면 재사용합니다."""
    text_hash = hashlib.md5(text.encode()).hexdigest()
    audio_dir = "assets/audio"
    
    if not os.path.exists(audio_dir):
        os.makedirs(audio_dir)
        
    file_path = os.path.join(audio_dir, f"{text_hash}.mp3")

    if os.path.exists(file_path):
        print(f"♻️ 캐시된 음성 파일을 사용합니다: {file_path}")
        with open(file_path, "rb") as f:
            return f.read()

    print("💰 새로운 음성을 생성합니다 (API 비용 발생)")
    try:
        response = client.audio.speech.create(
            model="tts-1",
            voice="nova", 
            input=text
        )
        response.write_to_file(file_path)
        
        with open(file_path, "rb") as f:
            return f.read()
    except Exception as e:
        print(f"❌ 음성 생성 오류: {e}")
        return None

# --- [2] 단원 개념 설명 (페르소나 강화) ---
def explain_concept(unit_name):
    """단원명을 바탕으로 '루미' 선생님이 개념 설명을 생성합니다."""
    prompt = f"""
    너는 수학 선생님인 토끼 캐릭터 '루미'야. 초등학교 5학년 학생들에게 아주 친절하고 상냥하게 말해줘.
    학생이 선택한 '{unit_name}' 단원에 대해 아주 쉽고 재미있는 비유를 들어서 설명해줘.
    
    [가이드라인]
    1. "안녕! 나는 루미 선생님이야!"처럼 친근하게 시작할 것.
    2. 초등학생이 이해하기 쉬운 비유를 하나 들어줄 것.
    3. 설명 마지막에는 "이해가 잘 되었니? 이제 문제를 하나 풀어볼까?"라고 물어봐줘.
    """
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": prompt}]
    )
    return response.choices[0].message.content

# --- [3] 실시간 질의응답 (RAG + 대화 기록 추가) ---
def ask_question_to_tutor(student_question, chat_history=[]):
    """
    학생의 질문을 받아 벡터 DB에서 관련 정보를 찾고 답변을 생성합니다.
    chat_history를 인자로 받아 앞선 대화 맥락을 파악합니다.
    """
    # 1. RAG 검색 (기존 로직 유지)
    search_results = search_problems(student_question, n_results=2)
    
    context_parts = []
    for doc, meta in zip(search_results['documents'][0], search_results['metadatas'][0]):
        context_parts.append(f"참고 문제: {doc}\n정답 및 풀이: {meta.get('풀이및정답', '정보 없음')}")
    
    context_text = "\n\n".join(context_parts)

    # 2. 메시지 구성 (대화 기록 포함)
    messages = [
        {"role": "system", "content": f"""
            너는 토끼 캐릭터 수학 선생님 '루미'야. 
            아래 [참고 자료]를 바탕으로 학생의 질문에 답해줘.
            
            [참고 자료]:
            {context_text}
            
            지침: 
            - 초등학생 5학년 눈높이에 맞게 상냥한 말투(~했어?, ~단다!)를 사용할 것.
            - 자료에 정답이 있다면 풀이 과정을 차근차근 설명해줄 것.
        """}
    ]
    
    # 앞선 대화 기록이 있다면 추가 (최근 3~5개 정도가 적당함)
    for msg in chat_history[-5:]:
        messages.append(msg)
        
    # 현재 질문 추가
    messages.append({"role": "user", "content": student_question})

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ Q&A 생성 오류: {e}")
        return "미안해, 루미 선생님이 잠깐 생각을 정리 중이야. 다시 한번만 물어봐 줄래?"