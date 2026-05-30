import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { v4 as uuidv4 } from 'uuid';

export const useTimelineStore = defineStore('timeline', () => {
  const tracks = ref([]);
  const subtitles = ref([]);
  const uploadedFiles = ref([]);
  const totalDuration = ref(60);
  const pixelsPerSecond = ref(50);
  const projectId = ref(uuidv4());
  const outputFormat = ref('MP3');
  const videoStyle = ref('AURORA');

  const trackTypes = [
    { type: 'BACKGROUND', name: '背景音乐', color: '#3b82f6', icon: '🎵' },
    { type: 'VOCAL', name: '人声', color: '#10b981', icon: '🎤' },
    { type: 'EFFECT', name: '特效音', color: '#f59e0b', icon: '✨' },
  ];

  const getTrackTypeInfo = (type) => {
    return trackTypes.find((t) => t.type === type) || trackTypes[0];
  };

  const addUploadedFile = (fileData) => {
    uploadedFiles.value.push({
      ...fileData,
      id: uuidv4(),
    });
  };

  const addTrack = (fileData, trackType) => {
    const track = {
      id: uuidv4(),
      type: trackType,
      file_path: fileData.file_path,
      file_name: fileData.original_name,
      start_timestamp: 0,
      duration: 10,
      volume: 1.0,
      fade_in: 0,
      fade_out: 0,
    };
    tracks.value.push(track);
    recalculateTotalDuration();
    return track;
  };

  const updateTrack = (trackId, updates) => {
    const index = tracks.value.findIndex((t) => t.id === trackId);
    if (index !== -1) {
      tracks.value[index] = { ...tracks.value[index], ...updates };
      recalculateTotalDuration();
      projectId.value = uuidv4();
    }
  };

  const removeTrack = (trackId) => {
    tracks.value = tracks.value.filter((t) => t.id !== trackId);
    recalculateTotalDuration();
    projectId.value = uuidv4();
  };

  const recalculateTotalDuration = () => {
    if (tracks.value.length === 0) {
      totalDuration.value = 60;
      return;
    }
    const maxEnd = Math.max(
      ...tracks.value.map((t) => t.start_timestamp + t.duration)
    );
    totalDuration.value = Math.ceil(maxEnd + 5);
  };

  const getTracksForExport = () => {
    return tracks.value.map((t) => ({
      id: t.id,
      type: t.type,
      file_path: t.file_path,
      start_timestamp: t.start_timestamp,
      duration: t.duration,
      volume: t.volume,
      fade_in: t.fade_in,
      fade_out: t.fade_out,
    }));
  };

  const getExportData = () => {
    const data = {
      project_id: projectId.value,
      tracks: getTracksForExport(),
      total_duration: totalDuration.value,
      sample_rate: 44100,
      bitrate: 192,
      output_format: outputFormat.value,
      subtitles: subtitles.value,
    };

    if (outputFormat.value === 'MP4') {
      data.video_config = {
        width: 1080,
        height: 1920,
        fps: 30,
        style: videoStyle.value,
      };
    }

    return data;
  };

  const addSubtitle = (data) => {
    const subtitle = {
      id: uuidv4(),
      text: data.text || '',
      start_time: data.start_time || 0,
      end_time: data.end_time || 5,
      font_color: data.font_color || '#FFFFFF',
      font_size: data.font_size || 48,
      align: data.align || 'center',
    };
    subtitles.value.push(subtitle);
    subtitles.value.sort((a, b) => a.start_time - b.start_time);
    return subtitle;
  };

  const updateSubtitle = (subtitleId, updates) => {
    const index = subtitles.value.findIndex((s) => s.id === subtitleId);
    if (index !== -1) {
      subtitles.value[index] = { ...subtitles.value[index], ...updates };
      subtitles.value.sort((a, b) => a.start_time - b.start_time);
    }
  };

  const removeSubtitle = (subtitleId) => {
    subtitles.value = subtitles.value.filter((s) => s.id !== subtitleId);
  };

  const clearSubtitles = () => {
    subtitles.value = [];
  };

  const setOutputFormat = (format) => {
    outputFormat.value = format;
  };

  const setVideoStyle = (style) => {
    videoStyle.value = style;
  };

  const clearAll = () => {
    tracks.value = [];
    subtitles.value = [];
    totalDuration.value = 60;
    projectId.value = uuidv4();
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    const ms = Math.floor((seconds % 1) * 100);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(2, '0')}`;
  };

  return {
    tracks,
    subtitles,
    uploadedFiles,
    totalDuration,
    pixelsPerSecond,
    projectId,
    outputFormat,
    videoStyle,
    trackTypes,
    getTrackTypeInfo,
    addUploadedFile,
    addTrack,
    updateTrack,
    removeTrack,
    addSubtitle,
    updateSubtitle,
    removeSubtitle,
    clearSubtitles,
    setOutputFormat,
    setVideoStyle,
    getExportData,
    clearAll,
    formatTime,
  };
});
