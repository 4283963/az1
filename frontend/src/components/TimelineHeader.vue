<template>
  <div class="timeline-header">
    <div class="track-labels-header">
      <span>轨道</span>
    </div>
    <div class="time-ruler" ref="rulerRef">
      <div
        v-for="mark in timeMarks"
        :key="mark.time"
        class="time-mark"
        :style="{ left: mark.position + 'px' }"
      >
        <div class="tick"></div>
        <span class="time-label">{{ mark.label }}</span>
      </div>
      <div
        v-for="secMark in secondMarks"
        :key="'sec-' + secMark.time"
        class="time-mark minor"
        :style="{ left: secMark.position + 'px' }"
      >
        <div class="tick minor"></div>
      </div>
    </div>
    <div class="timeline-controls">
      <span class="duration-label">总时长: {{ store.formatTime(store.totalDuration) }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useTimelineStore } from '../stores/timeline';

const store = useTimelineStore();
const rulerRef = ref(null);

const timeMarks = computed(() => {
  const marks = [];
  const interval = store.totalDuration > 120 ? 10 : store.totalDuration > 60 ? 5 : 2;
  for (let t = 0; t <= store.totalDuration; t += interval) {
    marks.push({
      time: t,
      position: t * store.pixelsPerSecond,
      label: store.formatTime(t),
    });
  }
  return marks;
});

const secondMarks = computed(() => {
  const marks = [];
  for (let t = 0; t <= store.totalDuration; t += 1) {
    marks.push({
      time: t,
      position: t * store.pixelsPerSecond,
    });
  }
  return marks;
});
</script>

<style scoped>
.timeline-header {
  display: flex;
  background: #16213e;
  border-bottom: 1px solid #2d3748;
  height: 50px;
  flex-shrink: 0;
}

.track-labels-header {
  width: 220px;
  min-width: 220px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  border-right: 1px solid #2d3748;
  font-size: 12px;
  font-weight: 600;
  color: #a0aec0;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.time-ruler {
  flex: 1;
  position: relative;
  overflow: hidden;
  height: 100%;
}

.time-mark {
  position: absolute;
  top: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.time-mark .tick {
  width: 1px;
  height: 12px;
  background: #4a5568;
  margin-top: 8px;
}

.time-mark.minor .tick {
  height: 6px;
  margin-top: 14px;
  background: #2d3748;
}

.time-label {
  font-size: 10px;
  color: #718096;
  margin-top: 2px;
  white-space: nowrap;
}

.timeline-controls {
  width: 180px;
  min-width: 180px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-left: 1px solid #2d3748;
}

.duration-label {
  font-size: 12px;
  color: #a0aec0;
  font-family: 'SF Mono', Monaco, monospace;
}
</style>
