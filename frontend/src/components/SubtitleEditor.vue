<template>
  <div class="subtitle-editor">
    <div class="editor-header">
      <h3>📝 字幕歌词</h3>
      <button @click="addNewSubtitle" class="btn-add">
        + 添加字幕
      </button>
    </div>

    <div v-if="store.subtitles.length === 0" class="empty-state">
      <p>暂无字幕</p>
      <p class="hint">点击上方按钮添加歌词字幕</p>
    </div>

    <div v-else class="subtitle-list">
      <div
        v-for="(subtitle, index) in store.subtitles"
        :key="subtitle.id"
        class="subtitle-item"
      >
        <div class="subtitle-header">
          <span class="subtitle-index">#{{ index + 1 }}</span>
          <button @click="removeSubtitle(subtitle.id)" class="btn-delete" title="删除">
            ✕
          </button>
        </div>

        <div class="subtitle-content">
          <textarea
            v-model="subtitle.text"
            @input="updateText(subtitle.id, subtitle.text)"
            placeholder="输入字幕文字..."
            class="subtitle-text"
            rows="2"
          ></textarea>

          <div class="time-controls">
            <div class="time-group">
              <label>开始</label>
              <input
                type="number"
                :value="subtitle.start_time.toFixed(2)"
                @change="updateStartTime(subtitle.id, $event)"
                min="0"
                step="0.1"
                class="time-input"
              />
              <span class="unit">s</span>
            </div>
            <div class="time-group">
              <label>结束</label>
              <input
                type="number"
                :value="subtitle.end_time.toFixed(2)"
                @change="updateEndTime(subtitle.id, $event)"
                min="0"
                step="0.1"
                class="time-input"
              />
              <span class="unit">s</span>
            </div>
          </div>
        </div>

        <div class="subtitle-timeline" @click="handleTimelineClick($event, subtitle)">
          <div
            class="subtitle-bar"
            :style="getSubtitleStyle(subtitle)"
          >
            <span class="subtitle-preview">{{ subtitle.text || '...' }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="format-selector">
      <h4>🎬 导出格式</h4>
      <div class="format-buttons">
        <button
          @click="store.setOutputFormat('MP3')"
          :class="{ active: store.outputFormat === 'MP3' }"
          class="format-btn"
        >
          🎵 仅音频 (MP3)
        </button>
        <button
          @click="store.setOutputFormat('MP4')"
          :class="{ active: store.outputFormat === 'MP4' }"
          class="format-btn"
        >
          🎥 带字幕视频 (MP4)
        </button>
      </div>

      <div v-if="store.outputFormat === 'MP4'" class="video-style-selector">
        <h5>视频风格</h5>
        <div class="style-buttons">
          <button
            v-for="style in videoStyles"
            :key="style.value"
            @click="store.setVideoStyle(style.value)"
            :class="{ active: store.videoStyle === style.value }"
            class="style-btn"
          >
            {{ style.icon }} {{ style.label }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useTimelineStore } from '../stores/timeline';

const store = useTimelineStore();

const videoStyles = [
  { value: 'AURORA', label: '极光渐变', icon: '🌌' },
  { value: 'WAVEFORM', label: '音波可视化', icon: '〰️' },
  { value: 'PARTICLES', label: '粒子效果', icon: '✨' },
  { value: 'GRADIENT', label: '纯色渐变', icon: '🎨' },
];

const addNewSubtitle = () => {
  const lastSubtitle = store.subtitles[store.subtitles.length - 1];
  const startTime = lastSubtitle ? lastSubtitle.end_time + 0.5 : 0;
  store.addSubtitle({
    text: '',
    start_time: startTime,
    end_time: startTime + 3,
  });
};

const updateText = (id, text) => {
  store.updateSubtitle(id, { text });
};

const updateStartTime = (id, event) => {
  const value = parseFloat(event.target.value);
  if (!isNaN(value) && value >= 0) {
    store.updateSubtitle(id, { start_time: value });
  }
};

const updateEndTime = (id, event) => {
  const value = parseFloat(event.target.value);
  if (!isNaN(value) && value > 0) {
    store.updateSubtitle(id, { end_time: value });
  }
};

const removeSubtitle = (id) => {
  if (confirm('确定删除这条字幕？')) {
    store.removeSubtitle(id);
  }
};

const getSubtitleStyle = (subtitle) => {
  const left = (subtitle.start_time / store.totalDuration) * 100;
  const width = ((subtitle.end_time - subtitle.start_time) / store.totalDuration) * 100;
  return {
    left: `${Math.min(100, Math.max(0, left))}%`,
    width: `${Math.min(100 - left, Math.max(1, width))}%`,
  };
};

const handleTimelineClick = (event, subtitle) => {
  console.log('Timeline clicked:', subtitle);
};
</script>

<style scoped>
.subtitle-editor {
  border-top: 1px solid #2d3748;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.editor-header h3 {
  font-size: 14px;
  color: #a0aec0;
  margin: 0;
}

.btn-add {
  background: #667eea;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-add:hover {
  background: #5a67d8;
}

.empty-state {
  text-align: center;
  padding: 24px 16px;
  color: #718096;
}

.empty-state p {
  font-size: 13px;
  margin: 0;
}

.empty-state .hint {
  font-size: 11px;
  margin-top: 8px;
}

.subtitle-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.subtitle-item {
  background: #1a1a2e;
  border: 1px solid #2d3748;
  border-radius: 10px;
  padding: 12px;
}

.subtitle-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.subtitle-index {
  font-size: 11px;
  color: #718096;
  font-weight: 600;
}

.btn-delete {
  background: none;
  border: none;
  color: #718096;
  cursor: pointer;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 4px;
  transition: all 0.2s;
}

.btn-delete:hover {
  background: #fc8181;
  color: white;
}

.subtitle-content {
  margin-bottom: 10px;
}

.subtitle-text {
  width: 100%;
  background: #0f0f1a;
  border: 1px solid #2d3748;
  border-radius: 6px;
  padding: 8px 10px;
  color: #eaeaea;
  font-size: 13px;
  resize: none;
  margin-bottom: 10px;
  font-family: inherit;
}

.subtitle-text:focus {
  outline: none;
  border-color: #667eea;
}

.time-controls {
  display: flex;
  gap: 16px;
}

.time-group {
  display: flex;
  align-items: center;
  gap: 6px;
}

.time-group label {
  font-size: 11px;
  color: #718096;
  width: 28px;
}

.time-input {
  width: 60px;
  background: #0f0f1a;
  border: 1px solid #2d3748;
  border-radius: 4px;
  padding: 4px 6px;
  color: #eaeaea;
  font-size: 11px;
  font-family: 'SF Mono', Monaco, monospace;
}

.time-input:focus {
  outline: none;
  border-color: #667eea;
}

.unit {
  font-size: 11px;
  color: #718096;
}

.subtitle-timeline {
  height: 28px;
  background: #0f0f1a;
  border-radius: 6px;
  position: relative;
  overflow: hidden;
}

.subtitle-bar {
  position: absolute;
  top: 4px;
  bottom: 4px;
  background: linear-gradient(135deg, #667eea88 0%, #764ba288 100%);
  border: 1px solid #667eea;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  align-items: center;
  padding: 0 8px;
}

.subtitle-preview {
  font-size: 10px;
  color: white;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.format-selector {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #2d3748;
}

.format-selector h4 {
  font-size: 13px;
  color: #a0aec0;
  margin: 0 0 12px 0;
}

.format-buttons {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.format-btn {
  flex: 1;
  padding: 10px 12px;
  border: 1px solid #2d3748;
  background: #1a1a2e;
  color: #a0aec0;
  border-radius: 8px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.format-btn.active {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.2);
  color: white;
}

.video-style-selector h5 {
  font-size: 12px;
  color: #718096;
  margin: 12px 0 8px 0;
}

.style-buttons {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.style-btn {
  padding: 6px 10px;
  border: 1px solid #2d3748;
  background: #1a1a2e;
  color: #a0aec0;
  border-radius: 6px;
  font-size: 11px;
  cursor: pointer;
  transition: all 0.2s;
}

.style-btn.active {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.2);
  color: white;
}
</style>
