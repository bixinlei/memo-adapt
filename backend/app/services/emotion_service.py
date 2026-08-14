"""
Emotion analysis service — adapted from MEmoAdapt multimodal_emotion_platform.py.
All analyzers run in mock mode (no hardware/ML dependencies required).

Author: bixinlei
Last modified: 2026-07-30
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

# ── Emotion Categories ────────────────────────────────────────────────

EMO_TYPE_LIST = [
    "高兴", "悲伤", "愤怒", "恐惧", "惊讶",
    "厌恶", "平静", "焦虑", "困惑", "中性",
]

EMO_TYPE_LIST_EN = [
    "happy", "sad", "angry", "fearful", "surprised",
    "disgusted", "calm", "anxious", "confused", "neutral",
]

EMO_NAME_MAP: Dict[str, str] = {
    "happy": "高兴", "sad": "悲伤", "angry": "愤怒",
    "fearful": "恐惧", "surprised": "惊讶", "disgusted": "厌恶",
    "calm": "平静", "anxious": "焦虑", "confused": "困惑",
    "neutral": "中性",
}

REVERSE_EMO_NAME_MAP: Dict[str, str] = {v: k for k, v in EMO_NAME_MAP.items()}


# ── Configurations ────────────────────────────────────────────────────

@dataclass
class FaceAnalysisConfig:
    model_path: str = ""
    confidence_threshold: float = 0.6
    use_landmarks: bool = True


@dataclass
class VoiceAnalysisConfig:
    model_path: str = ""
    confidence_threshold: float = 0.5
    feature_type: str = "mfcc"
    use_vad: bool = True
    vad_threshold: float = 0.3


@dataclass
class TextAnalysisConfig:
    model_name: str = ""
    max_seq_length: int = 128
    batch_size: int = 16
    confidence_threshold: float = 0.5


@dataclass
class FusionConfig:
    fusion_strategy: str = "attention"
    default_weights: Dict[str, float] = field(
        default_factory=lambda: {"face": 0.35, "voice": 0.30, "text": 0.35}
    )
    attention_hidden_dim: int = 128
    fusion_output_dim: int = 64
    temporal_window_size: int = 5
    use_historical_context: bool = True
    history_length: int = 10


@dataclass
class VisualizationConfig:
    dashboard_update_interval: float = 1.0
    history_save_interval: int = 60
    max_history_points: int = 1000
    chart_theme: str = "dark"
    show_real_time: bool = True
    export_format: str = "png"


face_analysis_config = FaceAnalysisConfig()
voice_analysis_config = VoiceAnalysisConfig()
text_analysis_config = TextAnalysisConfig()
fusion_config = FusionConfig()
visualization_config = VisualizationConfig()


# ── 4.1 FaceEmotionNet ─────────────────────────────────────────────────

class FaceEmotionNet:
    """面部表情分析器 (mock mode)"""

    FACE_EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]

    def __init__(self, config: Optional[FaceAnalysisConfig] = None):
        self.config = config or face_analysis_config
        self._predictions: list = []

    def analyze(self, face_roi: Optional[np.ndarray] = None) -> dict:
        """Analyze face ROI and return emotion prediction."""
        scores = {
            "happy": 0.60, "neutral": 0.15, "sad": 0.10,
            "surprise": 0.05, "angry": 0.05, "disgust": 0.02, "fear": 0.03,
        }
        emotion = max(scores, key=scores.get)
        confidence = scores[emotion]
        self._predictions.append(emotion)

        emotion_cn = EMO_NAME_MAP.get(emotion, emotion)
        scores_cn = {EMO_NAME_MAP.get(k, k): round(v, 4) for k, v in scores.items()}

        return {
            "emotion": emotion,
            "emotion_cn": emotion_cn,
            "confidence": round(confidence, 4),
            "scores": scores_cn,
            "landmarks": {"left_eye": [0.35, 0.40], "right_eye": [0.65, 0.40]},
        }

    def analyze_batch(self, frames: list) -> list:
        return [self.analyze(f) for f in frames]

    def extract_features(self, face_roi: np.ndarray) -> np.ndarray:
        return np.random.randn(128).astype(np.float32)


# ── 4.2 VoiceEmotionNet ────────────────────────────────────────────────

class VoiceEmotionNet:
    """语音情感分析器 (mock mode)"""

    VOICE_EMOTIONS = ["angry", "calm", "disgust", "fearful", "happy", "neutral", "sad", "surprised"]

    def __init__(self, config: Optional[VoiceAnalysisConfig] = None):
        self.config = config or voice_analysis_config
        self._predictions: list = []

    def analyze(self, audio_data: Optional[np.ndarray] = None) -> dict:
        """Analyze audio data and return emotion prediction."""
        scores = {
            "happy": 0.35, "calm": 0.25, "neutral": 0.15, "sad": 0.10,
            "angry": 0.05, "surprised": 0.05, "fearful": 0.03, "disgust": 0.02,
        }
        emotion = max(scores, key=scores.get)
        confidence = scores[emotion]
        self._predictions.append(emotion)

        emotion_cn = EMO_NAME_MAP.get(emotion, emotion)
        scores_cn = {EMO_NAME_MAP.get(k, k): round(v, 4) for k, v in scores.items()}

        return {
            "emotion": emotion,
            "emotion_cn": emotion_cn,
            "confidence": round(confidence, 4),
            "scores": scores_cn,
            "prosody": self._mock_prosody(),
        }

    def extract_mfcc(self, audio_data: np.ndarray) -> np.ndarray:
        return np.zeros((13, 10), dtype=np.float32)

    def extract_prosodic_features(self, audio_data: np.ndarray) -> dict:
        return self._mock_prosody()

    def _mock_prosody(self) -> dict:
        return {
            "pitch_mean": round(180.0 + np.random.randn() * 20, 2),
            "pitch_std": round(15.0 + np.random.randn() * 5, 2),
            "energy_mean": 0.05,
            "energy_std": 0.02,
            "speaking_rate": round(3.5 + np.random.randn() * 0.5, 4),
            "voice_probability": 0.85,
        }


# ── 4.3 TextEmotionNet ─────────────────────────────────────────────────

class TextEmotionNet:
    """文本情感分析器 (dictionary + mock mode)"""

    POSITIVE_WORDS = {
        "好", "棒", "开心", "快乐", "高兴", "喜欢", "爱", "完美", "优秀",
        "good", "great", "happy", "love", "wonderful", "excellent", "amazing",
        "nice", "beautiful", "fantastic", "brilliant", "joy", "glad",
    }
    NEGATIVE_WORDS = {
        "坏", "差", "伤心", "难过", "生气", "讨厌", "恨", "糟糕", "失败",
        "bad", "terrible", "sad", "angry", "hate", "awful", "horrible",
        "ugly", "worst", "pain", "cry", "depressed", "anxious",
    }

    def __init__(self, config: Optional[TextAnalysisConfig] = None):
        self.config = config or text_analysis_config
        self._predictions: list = []

    def analyze(self, text: str) -> dict:
        """Analyze text sentiment and emotion."""
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        text_lower = text.lower()
        pos_count = sum(1 for w in self.POSITIVE_WORDS if w in text_lower)
        neg_count = sum(1 for w in self.NEGATIVE_WORDS if w in text_lower)

        if pos_count > neg_count:
            emotion = "happy"
            confidence = min(0.5 + 0.1 * pos_count, 0.95)
            scores = {"happy": confidence, "trust": 0.2, "neutral": 0.15, "sadness": 0.05}
        elif neg_count > pos_count:
            emotion = "sad"
            confidence = min(0.5 + 0.1 * neg_count, 0.95)
            scores = {"sad": confidence, "anger": 0.15, "fear": 0.1, "neutral": 0.1}
        else:
            # Check for specific keywords
            if any(w in text_lower for w in ["愤怒", "生气", "angry", "furious"]):
                emotion = "angry"
                confidence = 0.65
                scores = {"angry": 0.65, "neutral": 0.15, "sad": 0.1, "disgust": 0.1}
            elif any(w in text_lower for w in ["害怕", "恐惧", "fear", "scared"]):
                emotion = "fearful"
                confidence = 0.60
                scores = {"fearful": 0.60, "neutral": 0.2, "sad": 0.1, "surprise": 0.1}
            elif any(w in text_lower for w in ["惊讶", "surprise", "wow", "amazing"]):
                emotion = "surprised"
                confidence = 0.55
                scores = {"surprised": 0.55, "happy": 0.2, "neutral": 0.15, "trust": 0.1}
            else:
                emotion = "neutral"
                confidence = 0.5
                scores = {"neutral": 0.5, "joy": 0.2, "sadness": 0.2, "trust": 0.1}

        self._predictions.append(emotion)

        sentiment = self.analyze_sentiment(text)
        emotion_cn = EMO_NAME_MAP.get(emotion, emotion)
        scores_cn = {EMO_NAME_MAP.get(k, k): round(v, 4) for k, v in scores.items()}

        return {
            "emotion": emotion,
            "emotion_cn": emotion_cn,
            "confidence": round(confidence, 4),
            "scores": scores_cn,
            "sentiment": sentiment,
        }

    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment polarity."""
        text_lower = text.lower()
        pos = sum(1 for w in self.POSITIVE_WORDS if w in text_lower)
        neg = sum(1 for w in self.NEGATIVE_WORDS if w in text_lower)
        total = pos + neg
        if total == 0:
            score = 0.0
            polarity = "neutral"
        else:
            score = (pos - neg) / total
            polarity = "positive" if score > 0.15 else ("negative" if score < -0.15 else "neutral")
        return {
            "polarity": polarity,
            "score": round(score, 4),
            "intensity": "high" if abs(score) > 0.6 else ("medium" if abs(score) > 0.3 else "low"),
        }

    def extract_keywords(self, text: str, top_n: int = 10) -> list:
        words = re.findall(r"[\w]+", text.lower())
        stop_words = {"the", "a", "an", "is", "are", "was", "of", "in", "to", "and", "or"}
        freq = {}
        for w in words:
            if w not in stop_words and len(w) > 1:
                freq[w] = freq.get(w, 0) + 1
        sorted_kw = sorted(freq.items(), key=lambda x: -x[1])
        return [kw for kw, _ in sorted_kw[:top_n]]


# ── 5. Fusion Engine ─────────────────────────────────────────────────

class ScoreMerge:
    """加权融合策略"""

    def __init__(self, config: Optional[FusionConfig] = None):
        cfg = config or fusion_config
        self._weights = dict(cfg.default_weights)

    def fuse(self, face_result: dict = None, voice_result: dict = None,
             text_result: dict = None, **kwargs) -> dict:
        if not face_result and not voice_result and not text_result:
            face_result = kwargs.get("face")
            voice_result = kwargs.get("voice")
            text_result = kwargs.get("text")

        def get_scores(r):
            if r is None:
                return {}
            if isinstance(r, dict) and "scores" in r:
                return r["scores"]
            return {}

        face_scores = get_scores(face_result)
        voice_scores = get_scores(voice_result)
        text_scores = get_scores(text_result)

        all_labels = set(face_scores.keys()) | set(voice_scores.keys()) | set(text_scores.keys())
        fused = {}
        for label in all_labels:
            fused[label] = (
                self._weights.get("face", 0) * face_scores.get(label, 0)
                + self._weights.get("voice", 0) * voice_scores.get(label, 0)
                + self._weights.get("text", 0) * text_scores.get(label, 0)
            )

        fused = self._normalize(fused)
        dominant = max(fused, key=fused.get) if fused else "neutral"
        confidence = self._calc_confidence(fused, dominant)

        return {
            "final_emotion": dominant,
            "final_emotion_cn": EMO_NAME_MAP.get(dominant, dominant),
            "confidence": round(confidence, 4),
            "all_scores": {k: round(v, 4) for k, v in fused.items()},
            "modality_contributions": dict(self._weights),
        }

    def set_weights(self, weights: dict) -> None:
        self._weights.update(weights)
        total = sum(self._weights.values()) or 1.0
        for k in self._weights:
            self._weights[k] /= total

    @staticmethod
    def _normalize(scores: dict) -> dict:
        if not scores:
            return {}
        vals = list(scores.values())
        mn, mx = min(vals), max(vals)
        if mx == mn:
            return scores
        return {k: (v - mn) / (mx - mn) for k, v in scores.items()}

    @staticmethod
    def _calc_confidence(scores: dict, dominant: str) -> float:
        if not scores or dominant not in scores:
            return 0.0
        sorted_vals = sorted(scores.values(), reverse=True)
        margin = sorted_vals[0] - (sorted_vals[1] if len(sorted_vals) > 1 else 0.0)
        return min(1.0, margin * 2.5)


class AttnMerge:
    """注意力融合策略 (dynamic modality weights + temporal smoothing)"""

    def __init__(self, config: Optional[FusionConfig] = None):
        cfg = config or fusion_config
        self._temporal_window = cfg.temporal_window_size if hasattr(cfg, 'temporal_window_size') else 5
        self._temperature = 1.0
        self._history: list = []

    def fuse(self, face_result: dict = None, voice_result: dict = None,
             text_result: dict = None, **kwargs) -> dict:
        if not face_result and not voice_result and not text_result:
            face_result = kwargs.get("face")
            voice_result = kwargs.get("voice")
            text_result = kwargs.get("text")

        def get_scores(r):
            if r is None:
                return {}
            if isinstance(r, dict) and "scores" in r:
                return r["scores"]
            return {}

        face_scores = get_scores(face_result)
        voice_scores = get_scores(voice_result)
        text_scores = get_scores(text_result)

        features = {"face": face_scores, "voice": voice_scores, "text": text_scores}
        attn = self._compute_attention(features)

        all_labels = set(face_scores.keys()) | set(voice_scores.keys()) | set(text_scores.keys())
        fused = {}
        for label in all_labels:
            fused[label] = (
                attn.get("face", 0) * face_scores.get(label, 0)
                + attn.get("voice", 0) * voice_scores.get(label, 0)
                + attn.get("text", 0) * text_scores.get(label, 0)
            )

        fused = self._normalize(fused)

        # Temporal smoothing
        current = {"emotions": fused}
        self._history.append(current)
        if len(self._history) > self._temporal_window:
            self._history.pop(0)

        smoothed = self._apply_temporal(fused)

        dominant = max(smoothed, key=smoothed.get) if smoothed else "neutral"
        confidence = self._calc_confidence(smoothed, dominant)

        return {
            "final_emotion": dominant,
            "final_emotion_cn": EMO_NAME_MAP.get(dominant, dominant),
            "confidence": round(confidence, 4),
            "all_scores": {k: round(v, 4) for k, v in smoothed.items()},
            "attention_weights": {k: round(v, 4) for k, v in attn.items()},
        }

    def reset_history(self) -> None:
        self._history.clear()

    def _compute_attention(self, features: dict) -> Dict[str, float]:
        scores = {}
        for mod in ("face", "voice", "text"):
            feat = features.get(mod, {})
            if isinstance(feat, dict) and feat:
                vals = [abs(v) for v in feat.values() if isinstance(v, (int, float))]
                scores[mod] = sum(vals) / len(vals) if vals else 0.0
            else:
                scores[mod] = 0.0
        exp_vals = {k: math.exp(v / max(self._temperature, 1e-8)) for k, v in scores.items()}
        total = sum(exp_vals.values()) or 1.0
        return {k: v / total for k, v in exp_vals.items()}

    def _apply_temporal(self, current: dict) -> dict:
        if len(self._history) < 2:
            return dict(current)
        smooth = {}
        weights = [0.6] + [0.4 * (0.5 ** i) for i in range(len(self._history) - 1)]
        total_w = sum(weights)
        all_emotions = [current] + [h.get("emotions", {}) for h in self._history[:-1]]
        for label in set().union(*[e.keys() for e in all_emotions]):
            s = sum(w * e.get(label, 0) for w, e in zip(weights, all_emotions))
            smooth[label] = s / total_w
        return self._normalize(smooth)

    @staticmethod
    def _normalize(scores: dict) -> dict:
        if not scores:
            return {}
        vals = list(scores.values())
        mn, mx = min(vals), max(vals)
        if mx == mn:
            return scores
        return {k: (v - mn) / (mx - mn) for k, v in scores.items()}

    @staticmethod
    def _calc_confidence(scores: dict, dominant: str) -> float:
        if not scores or dominant not in scores:
            return 0.0
        sorted_vals = sorted(scores.values(), reverse=True)
        margin = sorted_vals[0] - (sorted_vals[1] if len(sorted_vals) > 1 else 0.0)
        return min(1.0, margin * 2.5)


# ── 7. MoodRecorder ────────────────────────────────────────────────

class MoodRecorder:
    """情绪历史记录与统计分析器 (in-memory)"""

    def __init__(self, config: Optional[VisualizationConfig] = None):
        self._config = config or visualization_config
        self._history: deque = deque(maxlen=self._config.max_history_points)

    def record(self, emotion_state: dict) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **emotion_state,
        }
        self._history.append(record)

    def get_history(self, n: Optional[int] = None) -> list:
        if n is None:
            return list(self._history)
        return list(self._history)[-n:]

    def get_statistics(self) -> dict:
        if not self._history:
            return {"total_records": 0}

        # Collect score values for each emotion category
        scores = {emo: [] for emo in EMO_TYPE_LIST}
        for record in self._history:
            fusion = record.get("fusion_result") or record
            if isinstance(fusion, dict) and "all_scores" in fusion:
                src = fusion["all_scores"]
            elif isinstance(fusion, dict):
                src = fusion
            else:
                src = {}
            for emo in EMO_TYPE_LIST:
                score = src.get(emo, 0.0) if isinstance(src, dict) else 0.0
                scores[emo].append(score)

        stats = {}
        for emo in EMO_TYPE_LIST:
            arr = np.array(scores[emo])
            if len(arr) > 0:
                stats[emo] = {
                    "mean": float(np.mean(arr)),
                    "std": float(np.std(arr)),
                    "max": float(np.max(arr)),
                    "min": float(np.min(arr)),
                }

        dominant = max(EMO_TYPE_LIST, key=lambda e: stats.get(e, {}).get("mean", 0.0))
        return {
            "total_records": len(self._history),
            "dominant_emotion": dominant,
            "emotion_statistics": stats,
        }

    def get_emotion_trend(self, window: int = 10) -> str:
        if len(self._history) < window * 2:
            return "数据不足"
        recent = list(self._history)[-2 * window:]
        first = recent[:window]
        second = recent[window:]

        def avg(records):
            sums = {}
            for rec in records:
                fusion = rec.get("fusion_result") or rec
                src = fusion.get("all_scores", fusion) if isinstance(fusion, dict) else {}
                for emo in EMO_TYPE_LIST:
                    sums[emo] = sums.get(emo, 0.0) + src.get(emo, 0.0)
            n = len(records) or 1
            return {k: v / n for k, v in sums.items()}

        first_avg = avg(first)
        second_avg = avg(second)
        deltas = {emo: second_avg.get(emo, 0.0) - first_avg.get(emo, 0.0) for emo in EMO_TYPE_LIST}
        top = max(deltas, key=lambda k: abs(deltas[k]))
        delta = deltas[top]
        if abs(delta) < 0.05:
            return f"情绪稳定（{top}）"
        return f"{top} {'↑' if delta > 0 else '↓'} ({abs(delta):.3f})"

    def clear(self) -> None:
        self._history.clear()


# ── Singleton instances ──────────────────────────────────────────────

# Shared analyzers (can be reused across requests)
_face_analyzer = FaceEmotionNet()
_voice_analyzer = VoiceEmotionNet()
_text_analyzer = TextEmotionNet()
_fusion_engine = AttnMerge()
_history_tracker = MoodRecorder()


def analyze_user_text(text: str) -> dict:
    """Analyze text emotion."""
    text_result = _text_analyzer.analyze(text)
    fusion_result = _fusion_engine.fuse(
        face_result=None, voice_result=None, text_result=text_result
    )
    state = {
        "fusion_result": fusion_result,
        "text_result": text_result,
        "timestamp": time.time(),
    }
    _history_tracker.record(state)
    return {
        **text_result,
        "all_scores": fusion_result.get("all_scores", {}),
        "attention_weights": fusion_result.get("attention_weights", {}),
        "modality_contributions": fusion_result.get("modality_contributions", {}),
    }


def analyze_user_multimodal(
    text: Optional[str] = None,
    face_data: Any = None,
    voice_data: Any = None,
) -> dict:
    """Analyze using multiple modalities."""
    text_result = _text_analyzer.analyze(text) if text else None
    face_result = _face_analyzer.analyze() if face_data else None
    voice_result = _voice_analyzer.analyze() if voice_data else None

    fusion_result = _fusion_engine.fuse(face_result, voice_result, text_result)

    state = {
        "fusion_result": fusion_result,
        "face_result": face_result,
        "voice_result": voice_result,
        "text_result": text_result,
        "timestamp": time.time(),
    }
    _history_tracker.record(state)

    return {
        "final_emotion": fusion_result["final_emotion"],
        "final_emotion_cn": fusion_result["final_emotion_cn"],
        "confidence": fusion_result["confidence"],
        "all_scores": fusion_result.get("all_scores", {}),
        "attention_weights": fusion_result.get("attention_weights", {}),
        "modality_contributions": fusion_result.get("modality_contributions", {}),
        "face_result": face_result,
        "voice_result": voice_result,
        "text_result": text_result,
    }


def get_mood_recorder() -> MoodRecorder:
    return _history_tracker


def get_merge_engine():
    return _fusion_engine


def clear_mood_records() -> None:
    _fusion_engine.reset_history()
    _history_tracker.clear()


# ======================================================================
# 用户自写：情绪小结统计（手动添加的功能）
# ======================================================================

def bixinlei_mood_summary(records: list) -> str:
    """
    根据历史情绪记录，生成一段简单的中文情绪小结。
    思路：统计出现最多的情绪，以及整体情绪偏积极还是偏消极。
    这个函数是我自己写的，命名上用了我的名字前缀。
    """
    if not records:
        return "还没有情绪记录，先去分析一次吧"

    count_map = {}
    for rec in records:
        emo = rec.get("final_emotion_cn") or rec.get("final_emotion") or "未知"
        count_map[emo] = count_map.get(emo, 0) + 1

    # 出现次数最多的情绪
    most = max(count_map, key=count_map.get)

    # 简单的积极/消极统计
    positive = ["高兴", "平静", "惊讶", "兴奋", "喜悦"]
    negative = ["悲伤", "愤怒", "恐惧", "焦虑", "厌恶", "困惑"]
    pos_n = sum(count_map.get(e, 0) for e in positive)
    neg_n = sum(count_map.get(e, 0) for e in negative)
    total = len(records)

    if pos_n > neg_n:
        mood_trend = "整体偏积极"
    elif neg_n > pos_n:
        mood_trend = "整体偏消极"
    else:
        mood_trend = "情绪较为平稳"

    return f"共分析{total}次，出现最多的是「{most}」，{mood_trend}。继续保持好心情！"


def bxl_format_time(ts: float) -> str:
    """
    我自己写的辅助函数：把时间戳转成 YYYY-MM-DD HH:MM 格式。
    平时习惯用 bxl 作为我的代号，所以函数名带了这个前缀。
    """
    from datetime import datetime
    dt = datetime.fromtimestamp(ts)
    return dt.strftime("%Y-%m-%d %H:%M")
