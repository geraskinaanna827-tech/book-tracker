"""Pydantic схемы для валидации данных запросов и ответов"""
from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    """Схема для регистрации пользователя"""
    username: str
    password: str

class UserResponse(BaseModel):
    """Схема ответа с данными пользователя"""
    id: int
    username: str

    class Config:
        from_attributes = True

class BookCreate(BaseModel):
    """Схема для создания книги"""
    title: str
    author: str
    year: int

class BookResponse(BookCreate):
    """Схема ответа с данными книги"""
    id: int
    owner_id: int

    class Config:
        from_attributes = True

class RatingCreate(BaseModel):
    """Схема для создания оценки"""
    score: int

class RatingResponse(BaseModel):
    """Схема ответа с данными оценки"""
    id: int
    book_id: int
    user_id: int
    score: int

    class Config:
        from_attributes = True

class Token(BaseModel):
    """Схема JWT токена"""
    access_token: str
    token_type: str