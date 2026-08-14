<template>
  <div class="emotion-badge-widget" :style="{ '--badge-color': emotionInfo.color }">
    <div class="emotion-badge-widget__icon" :style="{ background: emotionInfo.gradient }">
      <span class="emotion-badge-widget__emoji">{{ emotionInfo.emoji }}</span>
    </div>
    <div class="emotion-badge-widget__info">
      <span class="emotion-badge-widget__label">{{ emotionInfo.label }}</span>
      <div class="emotion-badge-widget__bar">
        <div
          class="emotion-badge-widget__bar-fill"
          :style="{ width: `${confidencePercent}%`, background: emotionInfo.gradient }"
        ></div>
      </div>
    </div>
    <div class="emotion-badge-widget__confidence">
      {{ confidencePercent }}%
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useEmotionStore } from '@/stores/emotion'

const emotionStore = useEmotionStore()

const emotionInfo = computed(() => emotionStore.currentEmotionInfo)
const confidencePercent = computed(() => Math.round((emotionStore.confidence || 0) * 100))
</script>

<style lang="scss" scoped>
.emotion-badge-widget {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 6px 16px 6px 6px;
  border-radius: 100px;
  background: var(--emotion-light);
  border: 1px solid var(--border-color);
  transition: all var(--transition-normal);
  animation: fadeInUp 0.5s ease;

  &:hover {
    box-shadow: 0 0 20px var(--emotion-shadow);
    border-color: var(--emotion-primary);
  }

  &__icon {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__emoji {
    font-size: 1.1rem;
    filter: drop-shadow(0 1px 2px rgba(0,0,0,0.1));
  }

  &__info {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 50px;
  }

  &__label {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1;
  }

  &__bar {
    width: 50px;
    height: 4px;
    border-radius: 2px;
    background: var(--border-color);
    overflow: hidden;
  }

  &__bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  }

  &__confidence {
    font-size: 0.85rem;
    font-weight: 700;
    color: var(--emotion-primary);
    font-variant-numeric: tabular-nums;
  }
}
</style>
