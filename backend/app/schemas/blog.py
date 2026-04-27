from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserPublic


class BlogCreate(BaseModel):
    title: str
    content: str
    excerpt: Optional[str] = None
    cover_image: Optional[str] = None
    category: str = "Other"
    tags: Optional[str] = None
    is_published: bool = True

    @field_validator("title")
    @classmethod
    def title_length(cls, v):
        v = v.strip()
        if len(v) < 5:
            raise ValueError("Title must be at least 5 characters")
        if len(v) > 300:
            raise ValueError("Title must be under 300 characters")
        return v

    @field_validator("content")
    @classmethod
    def content_length(cls, v):
        if len(v.strip()) < 50:
            raise ValueError("Content must be at least 50 characters")
        return v


class BlogUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    cover_image: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    is_published: Optional[bool] = None


class BlogOut(BaseModel):
    id: int
    title: str
    slug: str
    content: str
    excerpt: Optional[str] = None
    cover_image: Optional[str] = None
    category: str
    tags: Optional[str] = None
    is_published: bool
    views: int
    read_time: int
    author_id: int
    author: UserPublic
    likes_count: int
    comments_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class BlogSummary(BaseModel):
    id: int
    title: str
    slug: str
    excerpt: Optional[str] = None
    cover_image: Optional[str] = None
    category: str
    tags: Optional[str] = None
    views: int
    read_time: int
    author: UserPublic
    likes_count: int
    comments_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class BlogList(BaseModel):
    blogs: List[BlogSummary]
    total: int
    page: int
    per_page: int
    total_pages: int


class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None

    @field_validator("content")
    @classmethod
    def content_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Comment cannot be empty")
        return v.strip()


class CommentOut(BaseModel):
    id: int
    content: str
    user: UserPublic
    blog_id: int
    parent_id: Optional[int] = None
    replies: Optional[List["CommentOut"]] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


CommentOut.model_rebuild()


class LikeOut(BaseModel):
    id: int
    user_id: int
    blog_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class BookmarkOut(BaseModel):
    id: int
    user_id: int
    blog_id: int
    blog: BlogSummary
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalyticsOut(BaseModel):
    total_blogs: int
    total_views: int
    total_likes: int
    total_comments: int
    top_blogs: List[BlogSummary]
    category_breakdown: dict