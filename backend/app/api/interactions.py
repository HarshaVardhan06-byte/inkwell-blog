from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from inkwell.inkwell.backend.app.schemas.blog import Blog
from app.models.interactions import Like, Comment, Bookmark, RecentlyViewed
from app.schemas.blog import (
    CommentCreate, CommentOut, LikeOut, BookmarkOut,
    BlogSummary, AnalyticsOut
)

router = APIRouter(tags=["Interactions"])


# ─── LIKES ────────────────────────────────────────────────────────────────────

@router.post("/likes", status_code=status.HTTP_201_CREATED)
def toggle_like(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    existing = db.query(Like).filter(
        Like.user_id == current_user.id, Like.blog_id == blog_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"liked": False, "likes_count": blog.likes_count - 1}
    else:
        like = Like(user_id=current_user.id, blog_id=blog_id)
        db.add(like)
        db.commit()
        db.refresh(blog)
        return {"liked": True, "likes_count": blog.likes_count}


@router.get("/likes")
def get_my_likes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    likes = db.query(Like).filter(Like.user_id == current_user.id).all()
    blog_ids = [l.blog_id for l in likes]
    blogs = db.query(Blog).filter(Blog.id.in_(blog_ids), Blog.is_published == True).all()
    return [BlogSummary.model_validate(b) for b in blogs]


@router.get("/blogs/{blog_id}/liked")
def check_liked(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    liked = db.query(Like).filter(
        Like.user_id == current_user.id, Like.blog_id == blog_id
    ).first()
    return {"liked": liked is not None}


# ─── COMMENTS ─────────────────────────────────────────────────────────────────

@router.post("/blogs/{blog_id}/comments", response_model=CommentOut, status_code=201)
def add_comment(
    blog_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    comment = Comment(
        content=comment_data.content,
        user_id=current_user.id,
        blog_id=blog_id,
        parent_id=comment_data.parent_id,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("/blogs/{blog_id}/comments", response_model=list[CommentOut])
def get_comments(blog_id: int, db: Session = Depends(get_db)):
    comments = (
        db.query(Comment)
        .filter(Comment.blog_id == blog_id, Comment.parent_id == None)
        .order_by(desc(Comment.created_at))
        .all()
    )
    return comments


@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    db.delete(comment)
    db.commit()


# ─── BOOKMARKS ────────────────────────────────────────────────────────────────

@router.post("/bookmarks", status_code=201)
def toggle_bookmark(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    existing = db.query(Bookmark).filter(
        Bookmark.user_id == current_user.id, Bookmark.blog_id == blog_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False}
    else:
        bookmark = Bookmark(user_id=current_user.id, blog_id=blog_id)
        db.add(bookmark)
        db.commit()
        return {"bookmarked": True}


@router.get("/bookmarks")
def get_my_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bookmarks = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.id)
        .order_by(desc(Bookmark.created_at))
        .all()
    )
    return [BlogSummary.model_validate(bm.blog) for bm in bookmarks if bm.blog and bm.blog.is_published]


@router.get("/blogs/{blog_id}/bookmarked")
def check_bookmarked(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bm = db.query(Bookmark).filter(
        Bookmark.user_id == current_user.id, Bookmark.blog_id == blog_id
    ).first()
    return {"bookmarked": bm is not None}


# ─── RECENTLY VIEWED ──────────────────────────────────────────────────────────

@router.get("/recently-viewed")
def get_recently_viewed(
    limit: int = Query(6, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recent = (
        db.query(RecentlyViewed)
        .filter(RecentlyViewed.user_id == current_user.id)
        .order_by(desc(RecentlyViewed.viewed_at))
        .limit(limit)
        .all()
    )
    return [BlogSummary.model_validate(rv.blog) for rv in recent if rv.blog and rv.blog.is_published]


# ─── ANALYTICS ────────────────────────────────────────────────────────────────

@router.get("/analytics/me", response_model=AnalyticsOut)
def get_my_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blogs = db.query(Blog).filter(Blog.author_id == current_user.id).all()

    total_views = sum(b.views for b in blogs)
    total_likes = sum(b.likes_count for b in blogs)
    total_comments = sum(b.comments_count for b in blogs)

    top_blogs = sorted(blogs, key=lambda b: b.views, reverse=True)[:5]

    category_breakdown = {}
    for blog in blogs:
        cat = blog.category
        if cat not in category_breakdown:
            category_breakdown[cat] = 0
        category_breakdown[cat] += 1

    return AnalyticsOut(
        total_blogs=len(blogs),
        total_views=total_views,
        total_likes=total_likes,
        total_comments=total_comments,
        top_blogs=[BlogSummary.model_validate(b) for b in top_blogs],
        category_breakdown=category_breakdown,
    )