# Author: bixinlei
# Date: 2026-07-30
"""Community service - posts, comments, likes, mood check-ins."""
import random
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException

from app.models import User
from app.database import get_db

# In-memory post store (no DB needed)
posts = []
comments = {}
likes = {}
mood_checkins = []
post_id_counter = 1
comment_id_counter = 1

# Default avatar URLs
AVATARS = [
    "https://api.dicebear.com/7.x/avataaars/svg?seed=happy",
    "https://api.dicebear.com/7.x/avataaars/svg?seed=calm",
    "https://api.dicebear.com/7.x/avataaars/svg?seed=creative",
    "https://api.dicebear.com/7.x/avataaars/svg?seed=friendly",
]


def create_post(user: User, content: str, mood: str = "", image_url: str = "") -> dict:
    global post_id_counter
    post = {
        "id": post_id_counter,
        "user_id": user.id,
        "username": user.username,
        "avatar": user.avatar or random.choice(AVATARS),
        "content": content,
        "mood": mood,
        "image_url": image_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "like_count": 0,
        "comment_count": 0,
        "is_liked": False,
    }
    post_id_counter += 1
    posts.insert(0, post)
    likes[post["id"]] = set()
    comments[post["id"]] = []
    return post


def get_posts(page: int = 1, page_size: int = 20, mood: str = "", user_id: int = None) -> dict:
    filtered = posts
    if mood:
        filtered = [p for p in filtered if p["mood"] == mood]
    if user_id:
        filtered = [p for p in filtered if p["user_id"] == user_id]
    
    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    page_posts = filtered[start:end]
    
    # Mark liked for user
    if user_id:
        for p in page_posts:
            p["is_liked"] = user_id in likes.get(p["id"], set())
            p["like_count"] = len(likes.get(p["id"], set()))
            p["comment_count"] = len(comments.get(p["id"], []))
    
    return {
        "posts": page_posts,
        "total": total,
        "page": page,
        "page_size": page_size,
        "has_more": end < total,
    }


def like_post(post_id: int, user_id: int) -> dict:
    if post_id not in likes:
        raise HTTPException(status_code=404, detail="帖子不存在")
    if user_id in likes[post_id]:
        likes[post_id].remove(user_id)
        action = "unliked"
    else:
        likes[post_id].add(user_id)
        action = "liked"
    return {"action": action, "like_count": len(likes[post_id])}


def add_comment(post_id: int, user: User, content: str) -> dict:
    global comment_id_counter
    if post_id not in comments:
        raise HTTPException(status_code=404, detail="帖子不存在")
    comment = {
        "id": comment_id_counter,
        "post_id": post_id,
        "user_id": user.id,
        "username": user.username,
        "avatar": user.avatar or random.choice(AVATARS),
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    comment_id_counter += 1
    comments[post_id].append(comment)
    return comment


def get_comments(post_id: int) -> list:
    return comments.get(post_id, [])


def checkin_mood(user: User, mood: str, note: str = "") -> dict:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # Check if already checked in today
    for c in mood_checkins:
        if c["user_id"] == user.id and c["date"] == today:
            c["mood"] = mood
            c["note"] = note
            c["updated_at"] = datetime.now(timezone.utc).isoformat()
            return c
    checkin = {
        "id": len(mood_checkins) + 1,
        "user_id": user.id,
        "username": user.username,
        "mood": mood,
        "note": note,
        "date": today,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    mood_checkins.append(checkin)
    return checkin


def get_mood_stats(user_id: int = None) -> dict:
    checkins = mood_checkins
    if user_id:
        checkins = [c for c in checkins if c["user_id"] == user_id]
    
    mood_count = {}
    for c in checkins:
        mood_count[c["mood"]] = mood_count.get(c["mood"], 0) + 1
    
    return {
        "total_checkins": len(checkins),
        "mood_distribution": mood_count,
        "streak": calculate_streak(checkins, user_id),
    }


def calculate_streak(checkins: list, user_id: int = None) -> int:
    """Calculate consecutive day streak."""
    from datetime import datetime, timedelta
    user_checkins = [c for c in checkins if user_id is None or c["user_id"] == user_id]
    dates = sorted(set(c["date"] for c in user_checkins), reverse=True)
    if not dates:
        return 0
    streak = 1
    for i in range(1, len(dates)):
        d1 = datetime.strptime(dates[i-1], "%Y-%m-%d")
        d2 = datetime.strptime(dates[i], "%Y-%m-%d")
        if (d1 - d2).days == 1:
            streak += 1
        else:
            break
    return streak


def get_hot_topics() -> list:
    """Get trending mood topics from recent posts."""
    moods = {}
    for p in posts[:50]:
        if p["mood"]:
            moods[p["mood"]] = moods.get(p["mood"], 0) + 1
    return sorted(moods.items(), key=lambda x: -x[1])[:5]
