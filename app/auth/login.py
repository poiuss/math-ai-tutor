import streamlit as st
import sqlite3

def login_page():
    st.title("👨‍🏫 AI Math Tutor 로그인")
    st.subheader("5학년 수학의 세계에 오신 것을 환영합니다!")

    # 로그인 폼 생성
    with st.form("login_form"):
        username = st.text_input("아이디", placeholder="아이디를 입력하세요")
        password = st.text_input("비밀번호", type="password", placeholder="비밀번호를 입력하세요")
        submit_button = st.form_submit_button("로그인")

        if submit_button:
            # DB 연결 및 확인
            conn = sqlite3.connect('database/user_db.sqlite')
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user = c.fetchone()
            conn.close()

            if user:
                st.success(f"{username}님, 환영합니다!")
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.rerun() # 화면 새로고침
            else:
                st.error("아이디 또는 비밀번호가 일치하지 않습니다.")