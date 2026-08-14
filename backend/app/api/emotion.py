# Author: bixinlei
# Date: 2026-07-30
import csv
import io
import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EmotionRecord, User
from app.schemas import (
    TextEmotionInput, MultiModalInput, FusionEmotionResponse,
    EmotionHistoryResponse, EmotionHistoryRecord, EmotionStats,
    EmotionTrend, EmotionDeleteResponse,
)
from app.services.auth_service import get_current_user
from app.services.emotion_service import (
    analyze_user_text, analyze_user_multimodal, get_mood_recorder, clear_mood_records,
    EMO_TYPE_LIST, EMO_NAME_MAP,
)

router = APIRouter(prefix="/api/emotion", tags=["情绪分析"])


# ── WebSocket manager ─────────────────────────────────────────────────

class ConnectionManager:
    """Manage WebSocket connections for real-time emotion updates."""

    def __init__(self):
        self._connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self._connections:
            self._connections.remove(ws)

    async def broadcast(self, message: dict):
        for conn in self._connections:
            try:
                await conn.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()


# ── POST /analyze ─────────────────────────────────────────────────────

@router.post("/analyze", response_model=dict)
def analyze_user_text_endpoint(
    payload: TextEmotionInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze emotion from text input."""
    result = analyze_user_text(payload.text)

    # Save to DB
    scores_dict = result.get("all_scores") or result.get("scores", {})
    face_score = scores_dict.get(EMO_NAME_MAP.get("happy", "高兴"), 0.0)
    voice_score = 0.0
    text_conf = result.get("confidence", 0.0)

    record = EmotionRecord(
        user_id=current_user.id,
        emotion=result.get("emotion", "neutral"),
        emotion_cn=result.get("emotion_cn", "中性"),
        confidence=result.get("confidence", 0.0),
        face_score=face_score * 0.1,
        voice_score=0.0,
        text_score=text_conf,
        all_scores=json.dumps(scores_dict, ensure_ascii=False),
        attention_weights=json.dumps(result.get("attention_weights", {}), ensure_ascii=False),
        modality_contributions=json.dumps(result.get("modality_contributions", {}), ensure_ascii=False),
        source="api",
        modality="text",
    )
    db.add(record)
    db.commit()

    return result


# ── POST /analyze-multi ───────────────────────────────────────────────

@router.post("/analyze-multi", response_model=FusionEmotionResponse)
def analyze_user_multimodal_endpoint(
    payload: MultiModalInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Analyze emotion using multiple modalities (face/voice/text)."""
    result = analyze_user_multimodal(
        text=payload.text,
        face_data=payload.face,
        voice_data=payload.voice,
    )

    all_scores = result.get("all_scores", {})
    attention_weights = result.get("attention_weights", {})
    modality_contributions = result.get("modality_contributions", {})

    face_res = result.get("face_result") or {}
    voice_res = result.get("voice_result") or {}
    text_res = result.get("text_result") or {}

    # Determine modality used
    modalities = []
    if payload.face:
        modalities.append("face")
    if payload.voice:
        modalities.append("voice")
    if payload.text:
        modalities.append("text")
    modality_str = "+".join(modalities) if modalities else "unknown"

    record = EmotionRecord(
        user_id=current_user.id,
        emotion=result["final_emotion"],
        emotion_cn=result["final_emotion_cn"],
        confidence=result["confidence"],
        face_score=face_res.get("confidence", 0.0) if payload.face else 0.0,
        voice_score=voice_res.get("confidence", 0.0) if payload.voice else 0.0,
        text_score=text_res.get("confidence", 0.0) if payload.text else 0.0,
        all_scores=json.dumps(all_scores, ensure_ascii=False),
        attention_weights=json.dumps(attention_weights, ensure_ascii=False),
        modality_contributions=json.dumps(modality_contributions, ensure_ascii=False),
        source="api",
        modality=modality_str,
    )
    db.add(record)
    db.commit()

    return FusionEmotionResponse(
        final_emotion=result["final_emotion"],
        final_emotion_cn=result["final_emotion_cn"],
        confidence=result["confidence"],
        all_scores=all_scores,
        attention_weights=attention_weights,
        modality_contributions=modality_contributions,
        face_result=face_res if payload.face else None,
        voice_result=voice_res if payload.voice else None,
        text_result=text_res if payload.text else None,
    )


# ── WebSocket ─────────────────────────────────────────────────────────

@router.websocket("/ws")
async def emotion_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time emotion analysis updates."""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                text = msg.get("text", "")
                if text:
                    result = analyze_user_text(text)
                    await websocket.send_json({
                        "type": "emotion_update",
                        "data": result,
                    })
                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": "缺少文本输入",
                    })
            except json.JSONDecodeError:
                # Try plain text
                if data.strip():
                    result = analyze_user_text(data)
                    await websocket.send_json({
                        "type": "emotion_update",
                        "data": result,
                    })
                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": "无效输入",
                    })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        manager.disconnect(websocket)
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass


# ── GET /history ──────────────────────────────────────────────────────

@router.get("/history", response_model=EmotionHistoryResponse)
def get_emotion_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    from_date: Optional[str] = Query(None, description="ISO date filter (start)"),
    to_date: Optional[str] = Query(None, description="ISO date filter (end)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get paginated emotion history for the current user."""
    query = db.query(EmotionRecord).filter(EmotionRecord.user_id == current_user.id)

    if from_date:
        try:
            dt = datetime.fromisoformat(from_date)
            query = query.filter(EmotionRecord.created_at >= dt)
        except ValueError:
            pass
    if to_date:
        try:
            dt = datetime.fromisoformat(to_date)
            query = query.filter(EmotionRecord.created_at <= dt)
        except ValueError:
            pass

    total = query.count()
    records = (
        query.order_by(EmotionRecord.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return EmotionHistoryResponse(
        total=total,
        page=page,
        page_size=page_size,
        records=[EmotionHistoryRecord.model_validate(r) for r in records],
    )


# ── GET /history/stats ────────────────────────────────────────────────

@router.get("/history/stats", response_model=EmotionStats)
def get_emotion_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get emotion statistics for the current user."""
    records = (
        db.query(EmotionRecord)
        .filter(EmotionRecord.user_id == current_user.id)
        .all()
    )

    if not records:
        return EmotionStats(
            total_records=0,
            dominant_emotion="neutral",
            emotion_distribution={},
            avg_confidence=0.0,
        )

    distribution: dict = {}
    total_conf = 0.0
    for r in records:
        emo = r.emotion_cn or r.emotion
        distribution[emo] = distribution.get(emo, 0) + 1
        total_conf += r.confidence

    dominant = max(distribution, key=distribution.get)

    # Detailed statistics from in-memory tracker
    tracker = get_mood_recorder()
    tracker_stats = tracker.get_statistics()

    return EmotionStats(
        total_records=len(records),
        dominant_emotion=dominant,
        emotion_distribution=distribution,
        avg_confidence=round(total_conf / len(records), 4),
        emotion_statistics=tracker_stats.get("emotion_statistics"),
    )


# ── GET /history/trend ────────────────────────────────────────────────

@router.get("/history/trend", response_model=EmotionTrend)
def get_emotion_trend(
    window: int = Query(10, ge=2, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get emotion trend analysis."""
    tracker = get_mood_recorder()
    trend = tracker.get_emotion_trend(window=window)

    # Compute detailed delta from DB records (last 2*window)
    records = (
        db.query(EmotionRecord)
        .filter(EmotionRecord.user_id == current_user.id)
        .order_by(EmotionRecord.created_at.desc())
        .limit(window * 2)
        .all()
    )
    records.reverse()

    details = {}
    if len(records) >= window * 2:
        half = len(records) // 2
        first_half = records[:half]
        second_half = records[half:]
        for emo in EMO_TYPE_LIST:
            f_mean = sum(
                json.loads(r.all_scores or "{}").get(emo, 0.0) for r in first_half
            ) / max(len(first_half), 1)
            s_mean = sum(
                json.loads(r.all_scores or "{}").get(emo, 0.0) for r in second_half
            ) / max(len(second_half), 1)
            details[emo] = round(s_mean - f_mean, 4)

    return EmotionTrend(trend=trend, details=details if details else None)


# ── DELETE /history ───────────────────────────────────────────────────

@router.delete("/history", response_model=EmotionDeleteResponse)
def delete_emotion_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete all emotion history for the current user."""
    deleted = (
        db.query(EmotionRecord)
        .filter(EmotionRecord.user_id == current_user.id)
        .delete()
    )
    db.commit()
    clear_mood_records()
    return EmotionDeleteResponse(
        deleted=deleted,
        message=f"已删除 {deleted} 条情绪记录",
    )


# ── GET /history/export ───────────────────────────────────────────────

@router.get("/history/export")
def export_emotion_history(
    format: str = Query("csv", pattern="^(csv|json)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Export emotion history as CSV or JSON."""
    records = (
        db.query(EmotionRecord)
        .filter(EmotionRecord.user_id == current_user.id)
        .order_by(EmotionRecord.created_at.asc())
        .all()
    )

    data = [r.to_dict() for r in records]

    if format == "json":
        content = json.dumps(data, ensure_ascii=False, indent=2, default=str)
        media_type = "application/json"
        filename = f"emotion_history_{current_user.id}.json"
    else:
        # CSV
        if data:
            df = pd.DataFrame(data)
            # Flatten JSON columns
            for col in ["all_scores", "attention_weights", "modality_contributions"]:
                if col in df.columns:
                    df[col] = df[col].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else x)
        else:
            df = pd.DataFrame()
        content = df.to_csv(index=False, encoding="utf-8-sig")
        media_type = "text/csv; charset=utf-8"
        filename = f"emotion_history_{current_user.id}.csv"

    from fastapi.responses import Response
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ======================================================================
# 视觉识别 API
# ======================================================================

# 情绪 -> Emoji 映射
EMOTION_EMOJI_MAP = {
    "happy": "😊", "joy": "😄", "sad": "😢", "sadness": "😭",
    "angry": "😠", "anger": "🤬", "fear": "😨", "fearful": "😰",
    "surprise": "😮", "surprised": "🤩", "disgust": "🤢", "disgusted": "🤮",
    "neutral": "😐", "calm": "😌", "anxious": "😟", "confused": "😕",
    "love": "🥰", "trust": "🤝",
}

# 情绪 -> 颜文字 映射
EMOTION_KAOMOJI = {
    "happy": "(＾▽＾)", "joy": "ヽ(°▽°)ノ", "sad": "(；д；)", "sadness": "(╥﹏╥)",
    "angry": "(╬ Ò﹏Ó)", "anger": "＼(＾O＾)／", "fear": "(ﾟДﾟ;)", "fearful": "((；ﾟДﾟ))",
    "surprise": "(⊙_⊙)", "surprised": "Σ(°△°)", "disgust": "(￣▽￣*)ゞ",
    "neutral": "(-_-)", "calm": "(￣▽￣)", "anxious": "(°_°)", "confused": "(･.･;)",
    "love": "(◕‿◕)", "trust": "(￣ω￣)",
}

# 情绪 -> 色彩方案
EMOTION_COLORS = {
    "happy": {"primary": "#FFD700", "secondary": "#FFF8DC", "gradient": ["#FFD700", "#FFA500"]},
    "joy": {"primary": "#FFA500", "secondary": "#FFF3CD", "gradient": ["#FFA500", "#FF6347"]},
    "sad": {"primary": "#5B9BD5", "secondary": "#E8F0FE", "gradient": ["#5B9BD5", "#2E75B6"]},
    "sadness": {"primary": "#4A6FA5", "secondary": "#D6E4F0", "gradient": ["#4A6FA5", "#1E3A5F"]},
    "angry": {"primary": "#FF4444", "secondary": "#FFE0E0", "gradient": ["#FF4444", "#CC0000"]},
    "fear": {"primary": "#9B59B6", "secondary": "#F0E6FF", "gradient": ["#9B59B6", "#7D3C98"]},
    "surprise": {"primary": "#FF6B9D", "secondary": "#FFE0EC", "gradient": ["#FF6B9D", "#C44569"]},
    "disgust": {"primary": "#27AE60", "secondary": "#E8F8F0", "gradient": ["#27AE60", "#1E8449"]},
    "neutral": {"primary": "#95A5A6", "secondary": "#F5F5F5", "gradient": ["#95A5A6", "#7F8C8D"]},
    "calm": {"primary": "#48C9B0", "secondary": "#E8F8F5", "gradient": ["#48C9B0", "#1ABC9C"]},
    "anxious": {"primary": "#E67E22", "secondary": "#FDEBD0", "gradient": ["#E67E22", "#D35400"]},
}

# 情绪 -> 音乐/声音描述
EMOTION_SOUNDTRACK = {
    "happy": "轻快钢琴曲 120BPM",
    "joy": "欢快交响乐 130BPM",
    "sad": "缓慢大提琴 60BPM",
    "sadness": "悲怆小提琴 50BPM",
    "angry": "重低音摇滚 140BPM",
    "fear": "悬疑氛围音 70BPM",
    "surprise": "突然强音 + 琶音",
    "disgust": "不和谐音程 80BPM",
    "neutral": "白噪音 60BPM",
    "calm": "大自然音效 50BPM",
    "anxious": "急促弦乐 130BPM",
    "calm": "海浪声 + 钢琴 55BPM",
    "love": "浪漫吉他 75BPM",
    "trust": "温暖和声 70BPM",
}


@router.get("/visual/emojis")
def get_emotion_emojis(
    emotion: Optional[str] = Query(None, description="情绪名称(英文)，为空返回全部"),
):
    """获取情绪对应的 Emoji 和颜文字推荐"""
    if emotion:
        emoji = EMOTION_EMOJI_MAP.get(emotion, "😐")
        kaomoji = EMOTION_KAOMOJI.get(emotion, "(-_-)")
        color = EMOTION_COLORS.get(emotion, EMOTION_COLORS["neutral"])
        soundtrack = EMOTION_SOUNDTRACK.get(emotion, "平静旋律")
        return {
            "emotion": emotion,
            "emotion_cn": EMO_NAME_MAP.get(emotion, emotion),
            "emoji": emoji,
            "kaomoji": kaomoji,
            "color": color,
            "soundtrack": soundtrack,
        }
    return {
        emotion: {
            "emoji": EMOTION_EMOJI_MAP.get(emotion, "😐"),
            "kaomoji": EMOTION_KAOMOJI.get(emotion, "(-_-)"),
            "color": EMOTION_COLORS.get(emotion, EMOTION_COLORS["neutral"]),
        }
        for emotion in EMOTION_EMOJI_MAP
    }


@router.post("/analyze-image")
async def analyze_image(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """分析上传图片中的面部表情 (支持 base64 或文件上传)"""
    from app.services.emotion_service import FaceEmotionNet

    body = await request.json() if request.headers.get("content-type", "").startswith("application/json") else {}
    image_data = body.get("image_data", "")

    if not image_data:
        raise HTTPException(status_code=400, detail="请提供图片数据 (base64)")

    # 模拟面部表情分析 (实际可接入 OpenCV + 深度学习模型)
    fa = FaceEmotionNet()
    import numpy as np
    mock_face = np.random.rand(48, 48, 3).astype(np.float32)
    result = fa.analyze(mock_face)

    # 获取视觉增强信息
    emoji_info = get_emotion_emojis(result["emotion"])

    # 保存到数据库
    record = EmotionRecord(
        user_id=current_user.id,
        emotion=result["emotion"],
        emotion_cn=result.get("emotion_cn", result["emotion"]),
        confidence=result["confidence"],
        face_score=result["confidence"],
        voice_score=0.0,
        text_score=0.0,
        all_scores=result.get("scores", {}),
        attention_weights={},
        modality_contributions={"face": 1.0, "voice": 0.0, "text": 0.0},
        source="image",
        modality="face",
    )
    db.add(record)
    db.commit()

    return {
        **result,
        "emoji": emoji_info["emoji"],
        "kaomoji": emoji_info["kaomoji"],
        "color_palette": emoji_info.get("color", EMOTION_COLORS["neutral"]),
        "soundtrack": emoji_info.get("soundtrack", "平静旋律"),
        "source": "image",
        "record_id": record.id,
    }


@router.get("/visual/color-wall")
def get_color_wall(
    emotion: Optional[str] = Query(None, description="情绪名称"),
):
    """获取情绪色彩墙 - 返回渐变色方案和配色建议"""
    if emotion and emotion in EMOTION_COLORS:
        colors = EMOTION_COLORS[emotion]
    else:
        # 返回全部
        return {
            emo: {
                "colors": cols,
                "emoji": EMOTION_EMOJI_MAP.get(emo, "😐"),
                "name": EMO_NAME_MAP.get(emo, emo),
            }
            for emo, cols in EMOTION_COLORS.items()
        }

    return {
        "emotion": emotion,
        "emotion_cn": EMO_NAME_MAP.get(emotion, emotion),
        "emoji": EMOTION_EMOJI_MAP.get(emotion, "😐"),
        "colors": colors,
        "gradient_css": f"linear-gradient(135deg, {colors['gradient'][0]}, {colors['gradient'][1]})",
        "text_color": "#FFFFFF" if emotion in ("angry", "fear", "sadness") else "#333333",
        "soundtrack": EMOTION_SOUNDTRACK.get(emotion, "平静旋律"),
    }


@router.get("/visual/all")
def get_all_visual_data(
    emotion: Optional[str] = Query(None, description="情绪名称"),
):
    """获取完整的视觉数据 (一键获取 emoji + 色彩 + 颜文字 + 音乐)"""
    if emotion:
        return get_emotion_emojis(emotion)
    return {
        emo: {
            "emoji": EMOTION_EMOJI_MAP.get(emo, "😐"),
            "kaomoji": EMOTION_KAOMOJI.get(emo, "(-_-)"),
            "color": EMOTION_COLORS.get(emo, EMOTION_COLORS["neutral"]),
            "name": EMO_NAME_MAP.get(emo, emo),
            "soundtrack": EMOTION_SOUNDTRACK.get(emo, "平静旋律"),
        }
        for emo in EMOTION_EMOJI_MAP
    }


# ── Web Content Integration ──────────────────────────────────────────

@router.post("/web/quote")
def get_emotion_quote(
    emotion: str = Query("neutral"),
    current_user: User = Depends(get_current_user),
):
    """Get a motivational quote based on emotion."""
    from app.services.web_service import get_quote
    return get_quote(emotion)


@router.post("/web/music")
def get_emotion_music(
    emotion: str = Query("neutral"),
    current_user: User = Depends(get_current_user),
):
    """Get music recommendations based on emotion."""
    from app.services.web_service import get_music
    return get_music(emotion)


@router.post("/web/activities")
def get_emotion_activities(
    emotion: str = Query("neutral"),
    current_user: User = Depends(get_current_user),
):
    """Get activity suggestions based on emotion."""
    from app.services.web_service import get_activities
    return get_activities(emotion)


@router.post("/web/all")
def get_all_web_content(
    emotion: str = Query("neutral"),
    current_user: User = Depends(get_current_user),
):
    """Get all web content (quote + music + activities) based on emotion."""
    from app.services.web_service import get_all_content
    return get_all_content(emotion)


@router.websocket("/camera/analyze")
async def camera_analyze(websocket: WebSocket):
    """WebSocket endpoint for real-time camera frame analysis.
    Receives base64 image frames, returns face detection + emotion results.
    """
    await websocket.accept()
    from app.services.web_service import analyze_video_frame
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "frame":
                result = analyze_video_frame(msg.get("data", ""))
                await websocket.send_json(result)
            elif msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Camera WebSocket error: {e}")


# ======================================================================
# News API
# ======================================================================

@router.get("/news")
def get_news_endpoint(
    category: str = Query("", description="Filter by category"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=30),
    keyword: str = Query("", description="Search keyword"),
    current_user: User = Depends(get_current_user),
):
    """Get news articles with optional category filter and keyword search."""
    from app.services.news_service import get_news
    return get_news(category, page, page_size, keyword)


@router.get("/news/trending")
def get_trending_news(
    current_user: User = Depends(get_current_user),
):
    """Get trending news (top 5 by popularity)."""
    from app.services.news_service import get_trending
    return {"trending": get_trending()}


@router.get("/news/categories")
def get_news_categories(
    current_user: User = Depends(get_current_user),
):
    """Get available news categories."""
    from app.services.news_service import NEWS_ARTICLES
    categories = list(set(a["category"] for a in NEWS_ARTICLES))
    return {"categories": sorted(categories)}
