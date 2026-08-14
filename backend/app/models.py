import json
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar = Column(String(500), default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    emotion_records = relationship("EmotionRecord", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "avatar": self.avatar,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EmotionRecord(Base):
    __tablename__ = "emotion_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    emotion = Column(String(50), nullable=False)
    emotion_cn = Column(String(50), default="")
    confidence = Column(Float, default=0.0)
    face_score = Column(Float, default=0.0)
    voice_score = Column(Float, default=0.0)
    text_score = Column(Float, default=0.0)
    all_scores = Column(Text, default="{}")  # JSON string
    attention_weights = Column(Text, default="{}")
    modality_contributions = Column(Text, default="{}")
    source = Column(String(50), default="api")
    modality = Column(String(20), default="text")  # text / face / voice / multimodal
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = relationship("User", back_populates="emotion_records")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "emotion": self.emotion,
            "emotion_cn": self.emotion_cn,
            "confidence": self.confidence,
            "face_score": self.face_score,
            "voice_score": self.voice_score,
            "text_score": self.text_score,
            "all_scores": self._safe_json(self.all_scores),
            "attention_weights": self._safe_json(self.attention_weights),
            "modality_contributions": self._safe_json(self.modality_contributions),
            "source": self.source,
            "modality": self.modality,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @staticmethod
    def _safe_json(value):
        if value is None:
            return {}
        if isinstance(value, dict):
            return value
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return {}


class SystemConfig(Base):
    __tablename__ = "system_configs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    key = Column(String(100), nullable=False, index=True)
    value = Column(Text, default="")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "user_id": self.user_id,
        }
