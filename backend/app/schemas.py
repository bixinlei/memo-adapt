from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ── Auth ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    email: str = Field(..., max_length=120)
    password: str = Field(..., min_length=4, max_length=128)


class UserLogin(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[str] = Field(None, max_length=120)
    avatar: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar: str = ""
    created_at: Any = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ── Emotion ────────────────────────────────────────────────────────────

class ModalityData(BaseModel):
    """Base for modality input data."""
    pass


class TextEmotionInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)


class FaceEmotionInput(BaseModel):
    """Face data as base64 image or feature array placeholder."""
    image_data: Optional[str] = None  # base64 encoded image
    features: Optional[List[float]] = None


class VoiceEmotionInput(BaseModel):
    """Voice data as base64 audio or feature array placeholder."""
    audio_data: Optional[str] = None  # base64 encoded audio
    features: Optional[List[float]] = None


class MultiModalInput(BaseModel):
    text: Optional[str] = None
    face: Optional[FaceEmotionInput] = None
    voice: Optional[VoiceEmotionInput] = None


class EmotionScoreItem(BaseModel):
    label: str
    score: float


class EmotionResponse(BaseModel):
    emotion: str
    emotion_cn: str
    confidence: float
    scores: Dict[str, float]
    sentiment: Optional[Dict[str, Any]] = None
    attention_weights: Optional[Dict[str, float]] = None
    modality_contributions: Optional[Dict[str, float]] = None
    all_scores: Optional[Dict[str, float]] = None


class FusionEmotionResponse(BaseModel):
    final_emotion: str
    final_emotion_cn: str
    confidence: float
    all_scores: Dict[str, float]
    attention_weights: Optional[Dict[str, float]] = None
    modality_contributions: Optional[Dict[str, float]] = None
    face_result: Optional[EmotionResponse] = None
    voice_result: Optional[EmotionResponse] = None
    text_result: Optional[EmotionResponse] = None


class EmotionHistoryRecord(BaseModel):
    id: int
    user_id: int
    emotion: str
    emotion_cn: str
    confidence: float
    face_score: float
    voice_score: float
    text_score: float
    all_scores: Any = {}
    attention_weights: Any = {}
    modality_contributions: Any = {}
    source: str
    modality: str
    created_at: Any = None

    class Config:
        from_attributes = True


class EmotionHistoryResponse(BaseModel):
    total: int
    page: int
    page_size: int
    records: List[EmotionHistoryRecord]


class EmotionStats(BaseModel):
    total_records: int
    dominant_emotion: str
    emotion_distribution: Dict[str, int]
    avg_confidence: float
    emotion_statistics: Optional[Dict[str, Dict[str, float]]] = None


class EmotionTrend(BaseModel):
    trend: str
    details: Optional[Dict[str, float]] = None


class EmotionDeleteResponse(BaseModel):
    deleted: int
    message: str


# ── Config ────────────────────────────────────────────────────────────

class ConfigUpdate(BaseModel):
    key: str = Field(..., max_length=100)
    value: str


class ConfigResponse(BaseModel):
    id: int
    key: str
    value: str
    user_id: Optional[int] = None

    class Config:
        from_attributes = True


class ConfigDefaultsResponse(BaseModel):
    """Returns the default system configuration."""
    emotion_categories: List[str]
    fusion_strategies: List[str] = ["weighted", "attention"]
    default_weights: Dict[str, float] = {"face": 0.35, "voice": 0.30, "text": 0.35}
    configs: Dict[str, Any] = {}
