<template>
  <div class="app-container">
    <header class="app-header">
      <h1>🎛️ 多轨音频剪辑系统</h1>
      <div class="header-actions">
        <button
          @click="handleExportClick"
          :disabled="isExporting"
          class="btn btn-primary"
          :class="{ 'btn-loading': isExporting }"
        >
          <span v-if="isExporting && retryCount > 0">
            重试中 ({{ retryCount }}/{{ maxRetries }})...
          </span>
          <span v-else-if="isExporting">
            🔄 导出中...
          </span>
          <span v-else>
            {{ store.outputFormat === 'MP4' ? '🎥 导出 MP4 视频' : '🎵 导出 MP3' }}
          </span>
        </button>
      </div>
    </header>

    <main class="app-main">
      <aside class="sidebar">
        <AudioUploader />
        <AudioLibrary />
        <SubtitleEditor />
      </aside>

      <section class="timeline-section">
        <TimelineHeader />
        <TimelineCanvas />
      </section>
    </main>

    <div v-if="exportResult" class="export-modal-overlay" @click="closeModal">
      <div class="export-modal" @click.stop>
        <template v-if="exportResult.success">
          <h3>✅ 导出成功</h3>
          <div class="export-success">
            <p>格式: {{ exportResult.data.output_format?.toUpperCase() || 'MP3' }}</p>
            <p>处理时长: {{ exportResult.data.process_duration?.toFixed(2) }}s</p>
            <a :href="exportResult.data.download_url" class="btn btn-success" download>
              📥 下载 {{ exportResult.data.output_format?.toUpperCase() || 'MP3' }}
            </a>
          </div>
        </template>

        <template v-else-if="exportResult.status === 'busy'">
          <h3 class="warning">⏳ 服务器繁忙</h3>
          <div class="export-busy">
            <p>{{ exportResult.message }}</p>
            <p class="hint">系统正在处理其他任务，请稍后重试</p>
            <div class="modal-actions">
              <button @click="retryExport" class="btn btn-primary">
                🔄 立即重试
              </button>
              <button @click="closeModal" class="btn btn-secondary">关闭</button>
            </div>
          </div>
        </template>

        <template v-else-if="exportResult.status === 'duplicate'">
          <h3 class="warning">⚠️ 请求已在处理中</h3>
          <div class="export-duplicate">
            <p>{{ exportResult.message }}</p>
            <p class="hint">请等待当前任务完成或刷新页面</p>
          </div>
          <button @click="closeModal" class="btn btn-secondary">知道了</button>
        </template>

        <template v-else>
          <h3 class="error">❌ 导出失败</h3>
          <p class="error-message">{{ exportResult.message }}</p>
          <div class="modal-actions">
            <button @click="retryExport" class="btn btn-primary">重试</button>
            <button @click="closeModal" class="btn btn-secondary">关闭</button>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useTimelineStore } from './stores/timeline';
import { mixAudio } from './api/client';
import AudioUploader from './components/AudioUploader.vue';
import AudioLibrary from './components/AudioLibrary.vue';
import SubtitleEditor from './components/SubtitleEditor.vue';
import TimelineHeader from './components/TimelineHeader.vue';
import TimelineCanvas from './components/TimelineCanvas.vue';

const store = useTimelineStore();
const isExporting = ref(false);
const exportResult = ref(null);
const retryCount = ref(0);
const maxRetries = ref(3);
let lastExportData = null;
let exportTimeoutId = null;

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const sleep = (seconds) => new Promise((resolve) => setTimeout(resolve, seconds * 1000));

const doExport = async (data) => {
  try {
    const result = await mixAudio(data);

    if (!result.success && result.status === 'busy' && retryCount.value < maxRetries.value) {
      retryCount.value++;
      const waitTime = Math.min(retryCount.value * 3, 10);
      await sleep(waitTime);
      return doExport(data);
    }

    return result;
  } catch (error) {
    if (error.response?.status === 503 && retryCount.value < maxRetries.value) {
      retryCount.value++;
      const waitTime = Math.min(retryCount.value * 3, 10);
      await sleep(waitTime);
      return doExport(data);
    }
    throw error;
  }
};

const handleExportClick = async () => {
  if (isExporting.value) {
    return;
  }

  if (store.tracks.length === 0) {
    alert('请先添加音频轨道');
    return;
  }

  if (exportTimeoutId) {
    return;
  }

  exportTimeoutId = setTimeout(() => {
    exportTimeoutId = null;
  }, 1000);

  isExporting.value = true;
  retryCount.value = 0;
  exportResult.value = null;

  try {
    const data = store.getExportData();
    lastExportData = data;

    console.log('Export data:', JSON.stringify(data, null, 2));
    const result = await doExport(data);
    exportResult.value = result;
  } catch (error) {
    exportResult.value = {
      success: false,
      status: error.response?.data?.status || 'failed',
      message: error.response?.data?.message || error.message || '网络请求失败',
    };
  } finally {
    isExporting.value = false;
  }
};

const retryExport = async () => {
  if (!lastExportData) {
    return;
  }

  exportResult.value = null;
  isExporting.value = true;
  retryCount.value = 0;

  try {
    const result = await doExport(lastExportData);
    exportResult.value = result;
  } catch (error) {
    exportResult.value = {
      success: false,
      status: error.response?.data?.status || 'failed',
      message: error.response?.data?.message || error.message || '网络请求失败',
    };
  } finally {
    isExporting.value = false;
  }
};

const closeModal = () => {
  exportResult.value = null;
};
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: #16213e;
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #2d3748;
}

.app-header h1 {
  font-size: 20px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
  text-decoration: none;
  display: inline-block;
}

.btn-secondary {
  background: #4a5568;
  color: white;
}

.app-main {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  width: 320px;
  background: #16213e;
  border-right: 1px solid #2d3748;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.timeline-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.export-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.export-modal {
  background: #1a1a2e;
  padding: 32px;
  border-radius: 16px;
  min-width: 400px;
  text-align: center;
  border: 1px solid #2d3748;
}

.export-modal h3 {
  margin-bottom: 20px;
  font-size: 18px;
}

.export-success {
  margin: 20px 0;
}

.export-success p {
  margin-bottom: 16px;
  color: #a0aec0;
}

.error {
  color: #fc8181;
}

.error-message {
  color: #fc8181;
  margin: 16px 0;
  word-break: break-all;
}

.warning {
  color: #f6ad55;
}

.btn-loading {
  position: relative;
  overflow: hidden;
}

.btn-loading::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  100% {
    left: 100%;
  }
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin-top: 20px;
}

.export-busy,
.export-duplicate {
  margin: 20px 0;
}

.export-busy p,
.export-duplicate p {
  color: #eaeaea;
  margin-bottom: 8px;
}

.export-busy .hint,
.export-duplicate .hint {
  font-size: 12px;
  color: #718096;
  margin-bottom: 16px;
}
</style>
