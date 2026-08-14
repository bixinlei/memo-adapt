"""Avatar upload endpoint."""
import os
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/upload", tags=["上传"])

# Avatar storage directory
AVATAR_DIR = Path(__file__).parent.parent / "static" / "avatars"
AVATAR_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a user avatar image."""
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        return {"error": "只支持图片文件"}, 400

    # Save file
    ext = os.path.splitext(file.filename or ".jpg")[1] or ".jpg"
    filename = f"avatar_{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
    filepath = AVATAR_DIR / filename

    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    # Update user avatar URL
    avatar_url = f"/static/avatars/{filename}"
    current_user.avatar = avatar_url
    db.commit()

    return {"avatar_url": avatar_url, "message": "头像更新成功"}
