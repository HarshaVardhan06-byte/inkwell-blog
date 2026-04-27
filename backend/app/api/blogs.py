from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, desc
from typing import Optional
import os
import uuid
import aiofiles

from app.core.database import get_db
from app.core.security import get_current_user, get_current_user_optional
from app.core.config import settings
from app.models.user import User
from inkwell.inkwell.backend.app.schemas.blog import Blog
from app.models.interactions import Like, RecentlyViewed, Bookmark
from app.schemas.blog import BlogCreate, BlogUpdate, BlogOut, BlogList, BlogSummary
from app.utils.helpers import generate_slug, calculate_read_time, generate_excerpt

router = APIRouter(prefix="/blogs", tags=["Blogs"])

VALID_CATEGORIES = [
    "Technology", "Programming", "Design", "Business",
    "Science", "Health", "Lifestyle", "Travel", "Food", "Other"
]

COVER_IMAGES = [
    "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800",
    "https://images.unsplash.com/photo-1542435503-ec7b0cb40c5c?w=800",
    "https://images.unsplash.com/photo-1456324504439-367cee3b3c32?w=800",
    "https://images.unsplash.com/photo-1486312338219-ce68d2c6f44d?w=800",
    "https://images.unsplash.com/photo-1515378791036-0648a3ef77b2?w=800",
    "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=800",
    "https://images.unsplash.com/photo-1488590528505-98d2b5aba04b?w=800",
    "https://images.unsplash.com/photo-1461749280684-dccba630e2f6?w=800",
]


def get_default_cover(blog_id: int) -> str:
    return COVER_IMAGES[blog_id % len(COVER_IMAGES)]


@router.post("", response_model=BlogOut, status_code=status.HTTP_201_CREATED)
def create_blog(
    blog_data: BlogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if blog_data.category not in VALID_CATEGORIES:
        blog_data.category = "Other"

    slug = generate_slug(blog_data.title)
    read_time = calculate_read_time(blog_data.content)
    excerpt = blog_data.excerpt or generate_excerpt(blog_data.content)

    blog = Blog(
        title=blog_data.title,
        slug=slug,
        content=blog_data.content,
        excerpt=excerpt,
        cover_image=blog_data.cover_image,
        category=blog_data.category,
        tags=blog_data.tags,
        is_published=blog_data.is_published,
        read_time=read_time,
        author_id=current_user.id,
    )
    db.add(blog)
    db.commit()
    db.refresh(blog)

    if not blog.cover_image:
        blog.cover_image = get_default_cover(blog.id)
        db.commit()
        db.refresh(blog)

    return blog


@router.get("", response_model=BlogList)
def get_blogs(
    page: int = Query(1, ge=1),
    per_page: int = Query(12, ge=1, le=50),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("latest", pattern="^(latest|title|category|popular)$"),
    author_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Blog).filter(Blog.is_published == True)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Blog.title.ilike(search_term),
                Blog.content.ilike(search_term),
                Blog.tags.ilike(search_term),
                Blog.excerpt.ilike(search_term),
            )
        )

    if category and category != "All":
        query = query.filter(Blog.category == category)

    if author_id:
        query = query.filter(Blog.author_id == author_id)

    # Sorting
    if sort_by == "latest":
        query = query.order_by(desc(Blog.created_at))
    elif sort_by == "title":
        query = query.order_by(Blog.title)
    elif sort_by == "category":
        query = query.order_by(Blog.category, desc(Blog.created_at))
    elif sort_by == "popular":
        query = query.order_by(desc(Blog.views), desc(Blog.created_at))

    total = query.count()
    blogs = query.offset((page - 1) * per_page).limit(per_page).all()
    total_pages = (total + per_page - 1) // per_page

    return BlogList(
        blogs=[BlogSummary.model_validate(b) for b in blogs],
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
    )


@router.get("/trending", response_model=list[BlogSummary])
def get_trending_blogs(limit: int = Query(6, ge=1, le=20), db: Session = Depends(get_db)):
    blogs = (
        db.query(Blog)
        .filter(Blog.is_published == True)
        .order_by(desc(Blog.views), desc(Blog.created_at))
        .limit(limit)
        .all()
    )
    return [BlogSummary.model_validate(b) for b in blogs]


@router.get("/recent", response_model=list[BlogSummary])
def get_recent_blogs(limit: int = Query(6, ge=1, le=20), db: Session = Depends(get_db)):
    blogs = (
        db.query(Blog)
        .filter(Blog.is_published == True)
        .order_by(desc(Blog.created_at))
        .limit(limit)
        .all()
    )
    return [BlogSummary.model_validate(b) for b in blogs]


@router.get("/categories", response_model=list[str])
def get_categories():
    return VALID_CATEGORIES


@router.get("/{blog_id}", response_model=BlogOut)
def get_blog(
    blog_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id, Blog.is_published == True).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    # Increment views
    blog.views += 1

    # Track recently viewed
    if current_user:
        existing = db.query(RecentlyViewed).filter(
            RecentlyViewed.user_id == current_user.id,
            RecentlyViewed.blog_id == blog_id,
        ).first()
        if existing:
            from sqlalchemy.sql import func
            existing.viewed_at = func.now()
        else:
            rv = RecentlyViewed(user_id=current_user.id, blog_id=blog_id)
            db.add(rv)

    db.commit()
    db.refresh(blog)
    return blog


@router.put("/{blog_id}", response_model=BlogOut)
def update_blog(
    blog_id: int,
    blog_data: BlogUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if blog.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this blog")

    update_dict = blog_data.model_dump(exclude_unset=True)
    if "title" in update_dict:
        blog.slug = generate_slug(update_dict["title"])
    if "content" in update_dict:
        blog.read_time = calculate_read_time(update_dict["content"])
        if not update_dict.get("excerpt"):
            blog.excerpt = generate_excerpt(update_dict["content"])

    for field, value in update_dict.items():
        setattr(blog, field, value)

    db.commit()
    db.refresh(blog)
    return blog


@router.delete("/{blog_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_blog(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if blog.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this blog")

    db.delete(blog)
    db.commit()


@router.post("/upload/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/gif", "image/webp"]:
        raise HTTPException(status_code=400, detail="Invalid image type. Use JPEG, PNG, GIF or WEBP")

    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Max 5MB")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, filename)

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(content)

    return {"url": f"/uploads/{filename}", "filename": filename}