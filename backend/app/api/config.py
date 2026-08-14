from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SystemConfig, User
from app.schemas import ConfigUpdate, ConfigResponse, ConfigDefaultsResponse
from app.services.auth_service import get_current_user
from app.services.emotion_service import EMO_TYPE_LIST, EMO_NAME_MAP

router = APIRouter(prefix="/api/config", tags=["系统配置"])


DEFAULT_CONFIGS = {
    "fusion_strategy": "attention",
    "face_weight": "0.35",
    "voice_weight": "0.30",
    "text_weight": "0.35",
    "temporal_window_size": "5",
    "confidence_threshold": "0.5",
    "language": "zh",
    "max_text_length": "512",
}


@router.get("", response_model=list[ConfigResponse])
def get_configs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all system configurations (global + user-specific)."""
    # Get global configs
    global_configs = db.query(SystemConfig).filter(SystemConfig.user_id.is_(None)).all()

    # Get user-specific overrides
    user_configs = (
        db.query(SystemConfig)
        .filter(SystemConfig.user_id == current_user.id)
        .all()
    )
    user_map = {c.key: c for c in user_configs}

    # Merge: user values override global
    merged_map = {c.key: c for c in global_configs}
    merged_map.update(user_map)

    # Add defaults for any missing keys
    for key, default_val in DEFAULT_CONFIGS.items():
        if key not in merged_map:
            # Return as a virtual ConfigResponse without saving
            pass  # We'll handle below

    result = []
    seen = set()
    for c in global_configs:
        if c.key in user_map:
            result.append(ConfigResponse.model_validate(user_map[c.key]))
        else:
            result.append(ConfigResponse.model_validate(c))
        seen.add(c.key)

    for c in user_configs:
        if c.key not in seen:
            result.append(ConfigResponse.model_validate(c))
            seen.add(c.key)

    # Add defaults not yet in result
    for key, default_val in DEFAULT_CONFIGS.items():
        if key not in seen:
            result.append(ConfigResponse(
                id=0,
                key=key,
                value=default_val,
                user_id=current_user.id,
            ))
            seen.add(key)

    return result


@router.put("", response_model=ConfigResponse)
def update_config(
    payload: ConfigUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create or update a configuration for the current user."""
    existing = (
        db.query(SystemConfig)
        .filter(
            SystemConfig.key == payload.key,
            SystemConfig.user_id == current_user.id,
        )
        .first()
    )

    if existing:
        existing.value = payload.value
    else:
        existing = SystemConfig(
            key=payload.key,
            value=payload.value,
            user_id=current_user.id,
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)
    return ConfigResponse.model_validate(existing)


@router.get("/defaults", response_model=ConfigDefaultsResponse)
def get_config_defaults():
    """Get default system configuration values."""
    return ConfigDefaultsResponse(
        emotion_categories=EMO_TYPE_LIST,
        fusion_strategies=["weighted", "attention"],
        default_weights={"face": 0.35, "voice": 0.30, "text": 0.35},
        configs=DEFAULT_CONFIGS,
    )
