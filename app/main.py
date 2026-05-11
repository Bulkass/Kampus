from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from datetime import datetime, timedelta
from jose import jwt
import os

# Создаём приложение
app = FastAPI(title="LMS Kampus", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# КОНФИГУРАЦИЯ
# ============================================
SECRET_KEY = "campus-secret-key-2026"
ALGORITHM = "HS256"

# ============================================
# ВРЕМЕННАЯ БАЗА ДАННЫХ
# ============================================
fake_users = {
    "student@campus.ru": {
        "id": 1, "email": "student@campus.ru", "password": "123456",
        "full_name": "Иванов К.С.", "role": "student", "group": "23-ИСП-3"
    },
    "teacher@campus.ru": {
        "id": 2, "email": "teacher@campus.ru", "password": "123456",
        "full_name": "Петрова Е.В.", "role": "teacher", "group": None
    }
}

schedule_data = [
    {"id": 1, "subject": "МДК 01.01", "teacher": "Петрова Е.В.", "room": "305", "task": "Создать ER-диаграмму",
     "file": "задание5.docx", "day": "Пн", "lesson": 1, "date": "04.02.2019", "group": "23-ИСП-3"},
    {"id": 2, "subject": "МДК 01.02", "teacher": "Сидоров А.Н.", "room": "412",
     "task": "Оформить пояснительную записку", "file": "praktika.docx", "day": "Пн", "lesson": 2, "date": "04.02.2019",
     "group": "23-ИСП-3"},
    {"id": 3, "subject": "МДК 02.01", "teacher": "Козлова М.И.", "room": "210", "task": "Подготовить презентацию",
     "file": None, "day": "Вт", "lesson": 1, "date": "05.02.2019", "group": "23-ИСП-3"},
]

assignments_data = [
    {"id": 1, "subject": "МДК 01.01", "task": "Создать структуру базы данных", "deadline": "23.04.2026",
     "file": "задание5.docx", "group": "23-ИСП-3"},
    {"id": 2, "subject": "МДК 01.02", "task": "Оформить отчёт по практике", "deadline": "25.04.2026",
     "file": "praktika.docx", "group": "23-ИСП-3"},
    {"id": 3, "subject": "МДК 02.01", "task": "Подготовить презентацию по теме", "deadline": "30.04.2026", "file": None,
     "group": "23-ИСП-3"},
    {"id": 4, "subject": "МДК 03.01", "task": "Написать конспект по параграфу 5", "deadline": "20.04.2026",
     "file": None, "group": "23-ИСП-3"},
]

grades_data = [
    {"student": "Курдин Р.А.", "subject": "МДК 01.01", "grades": {"04.02": "5", "11.02": "н"}, "avg": 4.8},
    {"student": "Янова С.А.", "subject": "МДК 01.01", "grades": {"04.02": "4", "11.02": "зач"}, "avg": 4.2},
]

submissions_data = [
    {"id": 1, "student": "Курдин Р.А", "file": "Пр1_Курдин_23-ИСП-3", "time": "16:08 28.03.2026", "comment": "",
     "grade": "5"},
    {"id": 2, "student": "Янова С.А", "file": "Пр1_ЯНОВА_23-ИСП-3", "time": "14:12 28.03.2026",
     "comment": "в задании 4 вторая часть решена другим способом", "grade": None},
]


# ============================================
# МОДЕЛИ
# ============================================
class LoginRequest(BaseModel):
    email: str
    password: str


class GradeRequest(BaseModel):
    submission_id: int
    grade: str
    comment: str = ""


# ============================================
# API: АВТОРИЗАЦИЯ
# ============================================
@app.post("/api/auth/login")
async def login(request: LoginRequest):
    user = fake_users.get(request.email)

    if not user or user["password"] != request.password:
        return JSONResponse(status_code=401, content={"detail": "Неверный email или пароль"})

    token_data = {
        "sub": str(user["id"]),
        "email": user["email"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(days=1)
    }

    access_token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "group": user.get("group")
        }
    }


# ============================================
# API: РАСПИСАНИЕ
# ============================================
@app.get("/api/schedule")
async def get_schedule(token: str = None, day: str = None):
    if not token:
        return JSONResponse(status_code=401, content={"detail": "Токен не предоставлен"})

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user = fake_users.get(payload.get("email"))
        if not user:
            return JSONResponse(status_code=401, content={"detail": "Пользователь не найден"})

        result = []
        for item in schedule_data:
            if user["role"] == "student" and item["group"] != user["group"]:
                continue
            if day and item["day"] != day:
                continue
            result.append(item)

        return result
    except:
        return JSONResponse(status_code=401, content={"detail": "Невалидный токен"})


# ============================================
# API: ЗАДАНИЯ
# ============================================
@app.get("/api/assignments")
async def get_assignments(token: str = None):
    if not token:
        return JSONResponse(status_code=401, content={"detail": "Токен не предоставлен"})

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user = fake_users.get(payload.get("email"))
        if not user:
            return JSONResponse(status_code=401, content={"detail": "Пользователь не найден"})

        result = []
        for item in assignments_data:
            if user["role"] == "student" and item["group"] != user["group"]:
                continue
            result.append(item)

        return result
    except:
        return JSONResponse(status_code=401, content={"detail": "Невалидный токен"})


# ============================================
# API: ОЦЕНКИ
# ============================================
@app.get("/api/grades")
async def get_grades(token: str = None):
    if not token:
        return JSONResponse(status_code=401, content={"detail": "Токен не предоставлен"})
    return grades_data


# ============================================
# API: РАБОТЫ СТУДЕНТОВ
# ============================================
@app.get("/api/submissions")
async def get_submissions(token: str = None):
    if not token:
        return JSONResponse(status_code=401, content={"detail": "Токен не предоставлен"})
    return submissions_data


@app.post("/api/submissions/{submission_id}/grade")
async def grade_submission(submission_id: int, request: GradeRequest, token: str = None):
    if not token:
        return JSONResponse(status_code=401, content={"detail": "Токен не предоставлен"})

    for sub in submissions_data:
        if sub["id"] == submission_id:
            sub["grade"] = request.grade
            sub["comment"] = request.comment
            return {"message": "Оценка сохранена", "grade": request.grade}

    return JSONResponse(status_code=404, content={"detail": "Работа не найдена"})


# ============================================
# СТАТИЧЕСКИЕ ФАЙЛЫ
# ============================================
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# ============================================
# ГЛАВНАЯ СТРАНИЦА И SPA МАРШРУТЫ
# ============================================
@app.get("/")
@app.get("/login")
@app.get("/student-schedule")
@app.get("/teacher-schedule")
@app.get("/assignments")
@app.get("/gradebook")
async def serve_spa():
    return FileResponse("static/index.html")


# ============================================
# ЗАПУСК
# ============================================
if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("🚀 Сервер: http://localhost:8000")
    print("📄 Вход: http://localhost:8000/login")
    print("👤 Студент: student@campus.ru / 123456")
    print("👤 Учитель: teacher@campus.ru / 123456")
    print("=" * 60)
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)