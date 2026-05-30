<template>
  <div class="timeline-canvas">
    <div class="empty-state" v-if="store.tracks.length === 0">
      <span class="empty-icon">🎚️</span>
      <p>暂无音频轨道</p>
      <p class="hint">从左侧音频库添加音频到轨道</p>
    </div>

    <div v-else class="tracks-container">
      <div
        v-for="(track, index) in store.tracks"
        :key="track.id"
        class="track-row"
      >
        <div class="track-label" :style="{ borderLeftColor: trackColor(track) }">
          <div class="track-info">
            <span class="track-icon">{{ trackIcon(track) }}</span>
            <div class="track-details">
              <p class="track-name">{{ track.file_name }}</p>
              <p class="track-type">{{ trackTypeName(track) }}</p>
            </div>
          </div>
          <button class="delete-btn" @click="removeTrack(track.id)" title="删除轨道">
            ✕
          </button>
        </div>

        <div
          class="track-content"
          ref="trackContentRef"
          @mousedown="handleTrackClick($event, track, index)"
        >
          <div
            class="audio-clip"
            :class="{ dragging: dragState.trackId === track.id }"
            :style="getClipStyle(track)"
            @mousedown.stop="startDrag($event, track, 'move')"
          >
            <div class="clip-header">
              <span class="clip-title">{{ track.file_name }}</span>
              <span class="clip-time">{{ store.formatTime(track.duration) }}</span>
            </div>
            <div class="clip-waveform">
              <div
                v-for="i in 30"
                :key="i"
                class="wave-bar"
                :style="{ height: getWaveformHeight(i) + '%' }"
              ></div>
            </div>
            <div
              class="resize-handle left"
              @mousedown.stop="startDrag($event, track, 'resize-left')"
            ></div>
            <div
              class="resize-handle right"
              @mousedown.stop="startDrag($event, track, 'resize-right')"
            ></div>
          </div>
        </div>

        <div class="track-controls">
          <div class="volume-control">
            <span class="control-label">音量</span>
            <input
              type="range"
              :value="track.volume"
              @input="updateVolume(track.id, $event)"
              min="0"
              max="2"
              step="0.01"
              class="volume-slider"
            />
            <span class="volume-value">{{ Math.round(track.volume * 100) }}%</span>
          </div>
          <div class="time-controls">
            <div class="time-input-group">
              <label>开始</label>
              <input
                type="number"
                :value="track.start_timestamp.toFixed(2)"
                @change="updateStartTime(track.id, $event)"
                min="0"
                step="0.1"
                class="time-input"
              />
              <span class="unit">s</span>
            </div>
            <div class="time-input-group">
              <label>时长</label>
              <input
                type="number"
                :value="track.duration.toFixed(2)"
                @change="updateDuration(track.id, $event)"
                min="0.1"
                step="0.1"
                class="time-input"
              />
              <span class="unit">s</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="dragState.active" class="drag-overlay" @mousemove="onDrag" @mouseup="endDrag" @mouseleave="endDrag"></div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useTimelineStore } from '../stores/timeline';

const store = useTimelineStore();
const trackContentRef = ref(null);

const dragState = reactive({
  active: false,
  trackId: null,
  type: null,
  startX: 0,
  startTimestamp: 0,
  startDuration: 0,
});

const trackColor = (track) => store.getTrackTypeInfo(track.type).color;
const trackIcon = (track) => store.getTrackTypeInfo(track.type).icon;
const trackTypeName = (track) => store.getTrackTypeInfo(track.type).name;

const getClipStyle = (track) => ({
  left: track.start_timestamp * store.pixelsPerSecond + 'px',
  width: track.duration * store.pixelsPerSecond + 'px',
  background: `linear-gradient(135deg, ${trackColor(track)}88 0%, ${trackColor(track)}44 100%)`,
  borderColor: trackColor(track),
});

const getWaveformHeight = (index) => {
  const base = 30 + Math.sin(index * 0.5) * 20 + Math.cos(index * 0.3) * 15;
  return Math.max(10, Math.min(80, base));
};

const handleTrackClick = (event, track, index) => {
  const rect = event.currentTarget.getBoundingClientRect();
  const clickX = event.clientX - rect.left;
  const timestamp = clickX / store.pixelsPerSecond;
  console.log('Track clicked at:', timestamp, 's');
};

const startDrag = (event, track, type) => {
  dragState.active = true;
  dragState.trackId = track.id;
  dragState.type = type;
  dragState.startX = event.clientX;
  dragState.startTimestamp = track.start_timestamp;
  dragState.startDuration = track.duration;
  event.preventDefault();
};

const onDrag = (event) => {
  if (!dragState.active || !dragState.trackId) return;

  const deltaX = event.clientX - dragState.startX;
  const deltaTime = deltaX / store.pixelsPerSecond;

  if (dragState.type === 'move') {
    const newTimestamp = Math.max(0, dragState.startTimestamp + deltaTime);
    store.updateTrack(dragState.trackId, { start_timestamp: newTimestamp });
  } else if (dragState.type === 'resize-right') {
    const newDuration = Math.max(0.5, dragState.startDuration + deltaTime);
    store.updateTrack(dragState.trackId, { duration: newDuration });
  } else if (dragState.type === 'resize-left') {
    const newDuration = Math.max(0.5, dragState.startDuration - deltaTime);
    const newTimestamp = dragState.startTimestamp + deltaTime;
    if (newTimestamp >= 0) {
      store.updateTrack(dragState.trackId, {
        start_timestamp: newTimestamp,
        duration: newDuration,
      });
    }
  }
};

const endDrag = () => {
  dragState.active = false;
  dragState.trackId = null;
  dragState.type = null;
};

const updateVolume = (trackId, event) => {
  const volume = parseFloat(event.target.value);
  store.updateTrack(trackId, { volume });
};

const updateStartTime = (trackId, event) => {
  const value = parseFloat(event.target.value);
  if (!isNaN(value) && value >= 0) {
    store.updateTrack(trackId, { start_timestamp: value });
  }
};

const updateDuration = (trackId, event) => {
  const value = parseFloat(event.target.value);
  if (!isNaN(value) && value > 0) {
    store.updateTrack(trackId, { duration: value });
  }
};

const removeTrack = (trackId) => {
  if (confirm('确定要删除此轨道吗？')) {
    store.removeTrack(trackId);
  }
};
</script>

<style scoped>
.timeline-canvas {
  flex: 1;
  overflow: auto;
  position: relative;
  background: #0f0f1a;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #718096;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-state p {
  font-size: 14px;
}

.empty-state .hint {
  font-size: 12px;
  margin-top: 8px;
  opacity: 0.7;
}

.tracks-container {
  min-width: 100%;
}

.track-row {
  display: flex;
  border-bottom: 1px solid #2d3748;
  min-height: 100px;
}

.track-label {
  width: 220px;
  min-width: 220px;
  padding: 12px;
  background: #16213e;
  border-right: 1px solid #2d3748;
  border-left: 4px solid;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.track-info {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.track-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.track-details {
  min-width: 0;
  flex: 1;
}

.track-name {
  font-size: 12px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.track-type {
  font-size: 10px;
  color: #718096;
  margin-top: 2px;
}

.delete-btn {
  background: none;
  border: none;
  color: #718096;
  cursor: pointer;
  font-size: 14px;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.2s;
  flex-shrink: 0;
}

.delete-btn:hover {
  background: #fc8181;
  color: white;
}

.track-content {
  flex: 1;
  position: relative;
  min-height: 100px;
  overflow: hidden;
  cursor: pointer;
}

.track-content::before {
  content: '';
  position: absolute;
  top: 0;
  bottom: 0;
  left: 0;
  right: 0;
  background-image: repeating-linear-gradient(
    90deg,
    transparent,
    transparent calc(50px - 1px),
    #2d374822 calc(50px - 1px),
    #2d374822 50px
  );
}

.audio-clip {
  position: absolute;
  top: 15px;
  height: 70px;
  border: 2px solid;
  border-radius: 8px;
  cursor: grab;
  overflow: hidden;
  transition: box-shadow 0.2s, transform 0.1s;
}

.audio-clip:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}

.audio-clip.dragging {
  cursor: grabbing;
  opacity: 0.9;
  transform: scale(1.01);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  z-index: 10;
}

.clip-header {
  padding: 6px 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11px;
  color: white;
  background: rgba(0, 0, 0, 0.3);
}

.clip-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 70%;
}

.clip-time {
  font-family: 'SF Mono', Monaco, monospace;
  opacity: 0.8;
}

.clip-waveform {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: calc(100% - 28px);
  padding: 4px 8px;
  gap: 2px;
}

.wave-bar {
  flex: 1;
  background: rgba(255, 255, 255, 0.4);
  border-radius: 2px;
  min-width: 2px;
  transition: height 0.2s;
}

.resize-handle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 8px;
  cursor: ew-resize;
  z-index: 2;
}

.resize-handle.left {
  left: 0;
}

.resize-handle.right {
  right: 0;
}

.resize-handle:hover {
  background: rgba(255, 255, 255, 0.2);
}

.track-controls {
  width: 180px;
  min-width: 180px;
  padding: 12px 10px;
  background: #16213e;
  border-left: 1px solid #2d3748;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.control-label {
  font-size: 10px;
  color: #718096;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 4px;
}

.volume-control {
  display: flex;
  flex-direction: column;
}

.volume-slider {
  width: 100%;
  height: 4px;
  -webkit-appearance: none;
  background: #2d3748;
  border-radius: 2px;
  outline: none;
}

.volume-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #667eea;
  cursor: pointer;
  transition: transform 0.2s;
}

.volume-slider::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}

.volume-value {
  font-size: 11px;
  color: #a0aec0;
  text-align: right;
  margin-top: 4px;
  font-family: 'SF Mono', Monaco, monospace;
}

.time-controls {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.time-input-group {
  display: flex;
  align-items: center;
  gap: 4px;
}

.time-input-group label {
  font-size: 10px;
  color: #718096;
  width: 28px;
}

.time-input {
  flex: 1;
  background: #1a1a2e;
  border: 1px solid #2d3748;
  border-radius: 4px;
  padding: 4px 6px;
  color: #eaeaea;
  font-size: 11px;
  font-family: 'SF Mono', Monaco, monospace;
  width: 60px;
}

.time-input:focus {
  outline: none;
  border-color: #667eea;
}

.unit {
  font-size: 10px;
  color: #718096;
}

.drag-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1000;
  cursor: grabbing;
}
</style>
