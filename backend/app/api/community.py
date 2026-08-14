"""Community API router - posts, comments, likes, mood check-ins."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models import User
from app.services.auth_service import get_current_user
from app.services.community_service import (
    create_post, get_posts, like_post, add_comment, get_comments,
    checkin_mood, get_mood_stats, get_hot_topics,
)

router = APIRouter(prefix="/api/community", tags=["社区"])


class PostCreate(BaseModel):
    content: str
    mood: str = ""
    image_url: str = ""


class CommentCreate(BaseModel):
    content: str


class CheckinCreate(BaseModel):
    mood: str
    note: str = ""


@router.post("/posts")
def create_post_endpoint(
    payload: PostCreate,
    current_user: User = Depends(get_current_user),
):
    """Create a new post."""
    return create_post(current_user, payload.content, payload.mood, payload.image_url)


@router.get("/posts")
def list_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    mood: str = Query("", description="Filter by mood"),
    current_user: User = Depends(get_current_user),
):
    """Get community posts."""
    return get_posts(page, page_size, mood, current_user.id)


@router.post("/posts/{post_id}/like")
def like_post_endpoint(
    post_id: int,
    current_user: User = Depends(get_current_user),
):
    """Like/unlike a post."""
    return like_post(post_id, current_user.id)


@router.get("/posts/{post_id}/comments")
def list_comments(
    post_id: int,
    current_user: User = Depends(get_current_user),
):
    """Get comments for a post."""
    return get_comments(post_id)


@router.post("/posts/{post_id}/comments")
def create_comment_endpoint(
    post_id: int,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
):
    """Add a comment to a post."""
    return add_comment(post_id, current_user, payload.content)


@router.post("/checkin")
def mood_checkin_endpoint(
    payload: CheckinCreate,
    current_user: User = Depends(get_current_user),
):
    """Daily mood check-in."""
    return checkin_mood(current_user, payload.mood, payload.note)


@router.get("/checkin/stats")
def checkin_stats(
    current_user: User = Depends(get_current_user),
):
    """Get mood check-in statistics."""
    return get_mood_stats(current_user.id)


@router.get("/hot-topics")
def hot_topics(
    current_user: User = Depends(get_current_user),
):
    """Get trending mood topics."""
    return {"topics": get_hot_topics()}
