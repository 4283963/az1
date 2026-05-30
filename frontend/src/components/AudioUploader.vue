<template>
  <div class="uploader">
    <h3>📁 上传音频</h3>
    <div
      class="upload-area"
      :class="{ 'drag-over': isDragOver, uploading: isUploading }"
      @dragover.prevent="handleDragOver"
      @dragleave="handleDragLeave"
      @drop.prevent="handleDrop"
      @click="triggerFileInput"
    >
      <input
        ref="fileInput"
        type="file"
        accept="audio/*"
        class="hidden-input"
        @change="handleFileSelect"
      />
      <div v-if="isUploading" class="upload-progress">
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: uploadProgress + '%' }"></div>
        </div>
        <p>上传中... {{ uploadProgress }}%</p>
      </div>
      <div v-else class="upload-placeholder">
        <span class="upload-icon">📤</span>
        <p>点击或拖拽音频文件到此处</p>
        <p class="hint">支持 MP3, WAV, OGG, FLAC, AAC</p>
      </div>
    </div>
    <div v-if="uploadError" class="error-text">{{ uploadError }}</div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useTimelineStore } from '../stores/timeline';
import { uploadAudio } from '../api/client';

const store = useTimelineStore();
const fileInput = ref(null);
const isDragOver = ref(false);
const isUploading = ref(false);
const uploadProgress = ref(0);
const uploadError = ref(null);

const triggerFileInput = () => {
  if (!isUploading.value) {
    fileInput.value.click();
  }
};

const handleDragOver = () => {
  isDragOver.value = true;
};

const handleDragLeave = () => {
  isDragOver.value = false;
};

const handleDrop = (e) => {
  isDragOver.value = false;
  const files = e.dataTransfer.files;
  if (files.length > 0) {
    processFile(files[0]);
  }
};

const handleFileSelect = (e) => {
  const files = e.target.files;
  if (files.length > 0) {
    processFile(files[0]);
  }
  e.target.value = '';
};

const processFile = async (file) => {
  if (!file.type.startsWith('audio/')) {
    uploadError.value = '请选择音频文件';
    return;
  }

  isUploading.value = true;
  uploadProgress.value = 0;
  uploadError.value = null;

  try {
    const result = await uploadAudio(file, (progress) => {
      uploadProgress.value = progress;
    });

    if (result.success) {
      store.addUploadedFile(result.data);
    } else {
      uploadError.value = result.message || '上传失败';
    }
  } catch (error) {
    uploadError.value = error.response?.data?.message || error.message || '上传失败';
  } finally {
    isUploading.value = false;
  }
};
</script>

<style scoped>
.uploader {
  padding: 16px;
  border-bottom: 1px solid #2d3748;
}

.uploader h3 {
  font-size: 14px;
  margin-bottom: 12px;
  color: #a0aec0;
}

.upload-area {
  border: 2px dashed #4a5568;
  border-radius: 12px;
  padding: 32px 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-area:hover,
.upload-area.drag-over {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.1);
}

.upload-area.uploading {
  cursor: not-allowed;
  opacity: 0.7;
}

.hidden-input {
  display: none;
}

.upload-icon {
  font-size: 32px;
  display: block;
  margin-bottom: 12px;
}

.upload-placeholder p {
  color: #a0aec0;
  font-size: 13px;
}

.hint {
  font-size: 11px !important;
  color: #718096 !important;
  margin-top: 8px;
}

.upload-progress {
  color: #667eea;
}

.progress-bar {
  width: 100%;
  height: 6px;
  background: #2d3748;
  border-radius: 3px;
  margin-bottom: 12px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea, #764ba2);
  border-radius: 3px;
  transition: width 0.2s;
}

.error-text {
  color: #fc8181;
  font-size: 12px;
  margin-top: 8px;
}
</style>
