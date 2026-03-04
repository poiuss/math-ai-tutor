import sqlite3
import os
import pandas as pd

# 1. 데이터베이스 초기화 (테이블 생성)
def init_db():
    if not os.path.exists('database'):
        os.makedirs('database')
        
    conn = sqlite3.connect('database/user_db.sqlite')
    c = conn.cursor()
    
    # 사용자 테이블
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT, current_unit TEXT)''')
    
    # 학습 이력 테이블 (문제풀이 결과 저장)
    c.execute('''CREATE TABLE IF NOT EXISTS learning_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  username TEXT, 
                  problem_id TEXT, 
                  unit TEXT, 
                  is_correct INTEGER, 
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    
    # 테스트 계정
    c.execute("INSERT OR IGNORE INTO users VALUES ('student01', '1234', 'None')")
    
    conn.commit()
    conn.close()

# 2. 학습 결과 저장
def save_history(username, problem_id, unit, is_correct):
    conn = sqlite3.connect('database/user_db.sqlite')
    c = conn.cursor()
    c.execute("INSERT INTO learning_history (username, problem_id, unit, is_correct) VALUES (?, ?, ?, ?)",
              (username, str(problem_id), unit, 1 if is_correct else 0))
    conn.commit()
    conn.close()

# 3. 학생의 전체 학습 이력 조회 (리포트용)
def get_user_history(username):
    conn = sqlite3.connect('database/user_db.sqlite')
    query = f"SELECT unit, is_correct, timestamp FROM learning_history WHERE username = '{username}'"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# 4. 틀린 문제 목록 조회 (오답 노트용)
def get_incorrect_problems(username):
    conn = sqlite3.connect('database/user_db.sqlite')
    # 마지막 상태가 오답(0)인 문제 ID들만 추출
    query = f"""
        SELECT problem_id FROM learning_history 
        WHERE username = '{username}' 
        GROUP BY problem_id 
        HAVING SUM(is_correct) = 0
    """
    incorrect_ids = pd.read_sql_query(query, conn)['problem_id'].tolist()
    conn.close()
    
    # CSV 데이터와 연동하여 문제 상세 내용 반환
    df = pd.read_csv('data/processed/math_tutor_dataset.csv')
    return df[df['ID'].astype(str).isin(incorrect_ids)].to_dict('records')