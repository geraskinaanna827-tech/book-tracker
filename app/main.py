"""Основной модуль приложения Book Tracker API"""
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import OAuth2PasswordRequestForm

from app import database, models, schemas, auth

# Создаем таблицы
database.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Book Tracker API")

def get_db():
    """Возвращает сессию базы данных"""
    db = database.session_local()
    try:
        yield db
    finally:
        db.close()

# ============ РЕГИСТРАЦИЯ ============
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Регистрация пользователя"""
    existing_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")

    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# ============ ВХОД ============
@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Вход в систему"""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Неверное имя пользователя или пароль"
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ============ КНИГИ (CRUD) ============
@app.post("/books", response_model=schemas.BookResponse)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    """Создание книги"""
    db_book = models.Book(**book.dict(), owner_id=1)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.get("/books", response_model=List[schemas.BookResponse])
def get_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Список книг"""
    return db.query(models.Book).offset(skip).limit(limit).all()

@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Детали книги"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return book

@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def update_book(book_id: int, book: schemas.BookCreate, db: Session = Depends(get_db)):
    """Обновление книги"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    db_book.title = book.title
    db_book.author = book.author
    db_book.year = book.year
    db.commit()
    db.refresh(db_book)
    return db_book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Удаление книги"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Книга не найдена")

    db.delete(db_book)
    db.commit()
    return {"message": "Книга удалена"}

# ============ ОЦЕНКИ ============
@app.post("/ratings", response_model=schemas.RatingResponse)
def add_rating(rating: schemas.RatingCreate, book_id: int, db: Session = Depends(get_db)):
    """Добавление оценки"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")

"""Основной модуль приложения Book Tracker API"""
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import OAuth2PasswordRequestForm

from app import database, models, schemas, auth

# Создаем таблицы
database.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Book Tracker API")

def get_db():
    """Возвращает сессию базы данных"""
    db = database.session_local()
    try:
        yield db
    finally:
        db.close()

# ============ АУТЕНТИФИКАЦИЯ ============
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Регистрация нового пользователя"""
    existing_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")

    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Вход в систему, получение JWT токена"""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Неверное имя пользователя или пароль"
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ============ КНИГИ (CRUD) - ТРЕБУЮТ ТОКЕН! ============
@app.post("/books", response_model=schemas.BookResponse)
def create_book(book: schemas.BookCreate, current_user = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    """Создание новой книги (требуется токен)"""
    db_book = models.Book(**book.dict(), owner_id=current_user.id)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.get("/books", response_model=List[schemas.BookResponse])
def get_books(db: Session = Depends(get_db), current_user = Depends(auth.get_current_user)):
    """Список всех книг (требуется токен)"""
    return db.query(models.Book).all()

@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db), current_user = Depends(auth.get_current_user)):
    """Информация о конкретной книге (требуется токен)"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return book

@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def update_book(book_id: int, book: schemas.BookCreate, db: Session = Depends(get_db), current_user = Depends(auth.get_current_user)):
    """Обновление книги (требуется токен)"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    db_book.title = book.title
    db_book.author = book.author
    db_book.year = book.year
    db.commit()
    db.refresh(db_book)
    return db_book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db), current_user = Depends(auth.get_current_user)):
    """Удаление книги (требуется токен)"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    db.delete(db_book)
    db.commit()
    return {"message": "Книга удалена"}

# ============ ОЦЕНКИ (требуют токен) ============
@app.post("/ratings", response_model=schemas.RatingResponse)
def add_rating(rating: schemas.RatingCreate, book_id: int, db: Session = Depends(get_db), current_user = Depends(auth.get_current_user)):
    """Постановка оценки книге (требуется токен)"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    # Проверяем, не оценивал ли уже этот пользователь
    existing = db.query(models.Rating).filter(
        models.Rating.book_id == book_id,
        models.Rating.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Вы уже оценили эту книгу")
    
    db_rating = models.Rating(book_id=book_id, user_id=current_user.id, score=rating.score)
    db.add(db_rating)
    db.commit()
    db.refresh(db_rating)
    return db_rating

# ============ БИЗНЕС-ЗАДАЧА (открытый доступ, без токена) ============
@app.get("/books/{book_id}/stats")
def get_book_statistics(book_id: int, db: Session = Depends(get_db)):
    """Статистика книги: средний рейтинг и рекомендация"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    
    ratings = db.query(models.Rating).filter(models.Rating.book_id == book_id).all()
    
    if not ratings:
        average_rating = 0
        recommendation = "Нет оценок. Будьте первым!"
    else:
        total_score = sum(r.score for r in ratings)
        average_rating = total_score / len(ratings)
        
        if average_rating >= 4.5:
            recommendation = "ШЕДЕВР! Обязательно к прочтению!"
        elif average_rating >= 3.5:
            recommendation = "Хорошая книга, рекомендую"
        elif average_rating >= 2.5:
            recommendation = "Среднячок, на любителя"
        else:
            recommendation = "Не рекомендую"
    
    return {
        "book_title": book.title,
        "author": book.author,
        "total_ratings": len(ratings),
        "average_rating": round(average_rating, 2),
        "recommendation": recommendation
    }

@app.get("/")
def root():
    """Корневой эндпоинт"""
    return {"message": "Book Tracker API работает!", "docs": "/docs"}