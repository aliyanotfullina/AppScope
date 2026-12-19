
from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey,
    Float, Numeric, BigInteger, Date, Text
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


# Пользователи
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    reviews = relationship("Review", back_populates="user")


# Категории приложений
class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)

    applications = relationship("Application", back_populates="category")


# Разработчики
class Developer(Base):
    __tablename__ = "developers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    country = Column(String(100))
    website = Column(String(255))

    applications = relationship("Application", back_populates="developer")


# Мобильные приложения
class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)

    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    developer_id = Column(Integer, ForeignKey("developers.id"), nullable=False)

    price = Column(Numeric(10, 2), default=0)
    rating = Column(Float, default=0)
    downloads = Column(BigInteger, default=0)
    platform = Column(String(50))
    release_date = Column(Date)

    category = relationship("Category", back_populates="applications")
    developer = relationship("Developer", back_populates="applications")
    reviews = relationship("Review", back_populates="application")


# Отзывы
class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)

    application_id = Column(
        Integer, ForeignKey("applications.id"), nullable=False
    )
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    rating = Column(Integer, nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    application = relationship("Application", back_populates="reviews")
    user = relationship("User", back_populates="reviews")
