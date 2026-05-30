import Joi from 'joi';

const audioTrackSchema = Joi.object({
  id: Joi.string().required(),
  type: Joi.string().valid('BACKGROUND', 'VOCAL', 'EFFECT').required(),
  file_path: Joi.string().required(),
  start_timestamp: Joi.number().min(0).required(),
  duration: Joi.number().min(0).required(),
  volume: Joi.number().min(0).max(2).required(),
  fade_in: Joi.number().min(0).optional(),
  fade_out: Joi.number().min(0).optional(),
});

const subtitleSchema = Joi.object({
  id: Joi.string().required(),
  text: Joi.string().min(1).max(500).required(),
  start_time: Joi.number().min(0).required(),
  end_time: Joi.number().min(0).required(),
  font_color: Joi.string().pattern(/^#?[0-9A-Fa-f]{6,8}$/).optional(),
  font_size: Joi.number().integer().min(12).max(120).optional(),
  align: Joi.string().valid('left', 'center', 'right').optional(),
});

const videoConfigSchema = Joi.object({
  format: Joi.string().valid('MP3', 'MP4').default('MP3'),
  width: Joi.number().integer().min(320).max(7680).default(1080),
  height: Joi.number().integer().min(240).max(4320).default(1920),
  fps: Joi.number().integer().min(15).max(60).default(30),
  style: Joi.string().valid('AURORA', 'WAVEFORM', 'PARTICLES', 'GRADIENT').default('AURORA'),
  background_color: Joi.string().pattern(/^#?[0-9A-Fa-f]{6,8}$/).optional(),
  cover_image: Joi.string().optional(),
});

export const mixRequestSchema = Joi.object({
  project_id: Joi.string().required(),
  tracks: Joi.array().items(audioTrackSchema).min(1).required(),
  total_duration: Joi.number().min(0).required(),
  sample_rate: Joi.number().integer().min(8000).max(192000).default(44100),
  bitrate: Joi.number().integer().min(32).max(320).default(192),
  output_format: Joi.string().valid('MP3', 'MP4').default('MP3'),
  subtitles: Joi.array().items(subtitleSchema).default([]),
  video_config: videoConfigSchema.optional(),
});

export const validateMixRequest = (data) => {
  const { error, value } = mixRequestSchema.validate(data, { abortEarly: false });
  if (error) {
    const errors = error.details.map((d) => d.message);
    return { valid: false, errors, value: null };
  }
  return { valid: true, errors: null, value };
};
