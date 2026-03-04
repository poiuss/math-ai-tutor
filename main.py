"""
main.py
FastAPI 서버

역할
1) frontend 폴더(HTML/CSS/JS) 웹으로 서빙
2) 로그인 API 제공
3) Streamlit -> html/JS로 프론트 전환
4) DB 연동 (SQLite) 

실행
uvicorn main:app --reload

접속
http://127.0.0.1:8000
"""

import sqlite3
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# FastAPI 앱 생성
app = FastAPI()


# 개발 편의를 위한 CORS 설정
# 프론트와 백엔드가 같은 서버라 사실 필요 없지만
# 팀 작업 중 브라우저 오류 방지용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ----------------------------------
# HTML 프론트 서빙
# ----------------------------------

# frontend 폴더를 웹으로 연결
app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend")


# 루트 접속 시 로그인 페이지로 이동
@app.get("/")
def root():
    return RedirectResponse(url="/frontend/login.html")


# ----------------------------------
# 로그인 API
# ----------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(req: LoginRequest):

    # Streamlit에서 사용하던 동일 DB
    db_path = "database/user_db.sqlite"

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute(
        "SELECT 1 FROM users WHERE username=? AND password=?",
        (req.username, req.password)
    )

    ok = cur.fetchone() is not None

    conn.close()

    return {"success": ok}
