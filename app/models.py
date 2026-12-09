#How data is stored is PostgreSQL
from sqlalchemy import Identity, String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=False, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False,)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False,)
    password: Mapped[str] = mapped_column(String(25), unique=False, nullable=False)
    posts: Mapped[List["Post"]] = relationship(back_populates="user")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    title: Mapped[str] = mapped_column(String(50), unique=True, nullable=False,)
    description: Mapped[str] = mapped_column(String(255), unique=True, nullable=False,)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="posts")
    comments: Mapped[list["Comment"]] = relationship(back_populates="post")
    post_likes: Mapped[int] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    text: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    comment_likes: Mapped[int] = mapped_column()
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"))
    post: Mapped["Post"] = relationship(back_populates="comments")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())