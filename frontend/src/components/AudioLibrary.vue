<template>
  <div class="library">
    <h3>🎵 音频库</h3>

    <div v-if="store.uploadedFiles.length === 0" class="empty-state">
      <p>暂无上传的音频</p>
      <p class="hint">请先上传音频文件</p>
    </div>

    <div v-else class="file-list">
      <div v-for="file in store.uploadedFiles" :key="file.id" class="file-item">
        <div class="file-info">
          <span class="file-icon">🎶</span>
          <div class="file-details">
            <p class="file-name">{{ file.original_name }}</p>
            <p class="file-size">{{ formatSize(file.size) }}</p>
          </div>
        </div>
        <div class="file-actions">
          <div class="type-selector">
            <button
              v-for="type in store.trackTypes"
              :key="type.type"
              class="type-btn"
              :style="{ background: type.color }"
              :title="`添加为${type.name}`"
              @click="addTrack(file, type.type)"
            >
              {{ type.icon }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useTimelineStore } from '../stores/timeline';

const store = useTimelineStore();

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
};

const addTrack = (file, type) => {
  store.addTrack(file, type);
};
</script>

<style scoped>
.library {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.library h3 {
  font-size: 14px;
  margin-bottom: 12px;
  color: #a0aec0;
}

.empty-state {
  text-align: center;
  padding: 40px 16px;
  color: #718096;
}

.empty-state p {
  font-size: 13px;
}

.empty-state .hint {
  font-size: 11px;
  margin-top: 8px;
}

.file-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.file-item {
  background: #1a1a2e;
  border: 1px solid #2d3748;
  border-radius: 10px;
  padding: 12px;
  transition: all 0.2s;
}

.file-item:hover {
  border-color: #4a5568;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.file-icon {
  font-size: 24px;
}

.file-details {
  flex: 1;
  min-width: 0;
}

.file-name {
  font-size: 13px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-size {
  font-size: 11px;
  color: #718096;
  margin-top: 2px;
}

.file-actions {
  display: flex;
  justify-content: flex-end;
}

.type-selector {
  display: flex;
  gap: 6px;
}

.type-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.type-btn:hover {
  transform: scale(1.1);
}
</style>
