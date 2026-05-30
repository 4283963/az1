import express from 'express';
import multer from 'multer';
import { v4 as uuidv4 } from 'uuid';
import path from 'path';
import fs from 'fs';
import { config } from './config.js';
import { logger } from './logger.js';
import { validateMixRequest } from './validation.js';
import { grpcClient } from './grpcClient.js';

const router = express.Router();

const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, config.upload.dir);
  },
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname);
    const filename = `${uuidv4()}${ext}`;
    cb(null, filename);
  },
});

const upload = multer({
  storage,
  limits: {
    fileSize: config.upload.maxSize,
  },
  fileFilter: (req, file, cb) => {
    const allowedTypes = /\.(mp3|wav|ogg|flac|aac)$/i;
    if (allowedTypes.test(path.extname(file.originalname))) {
      cb(null, true);
    } else {
      cb(new Error('Only audio files are allowed'));
    }
  },
});

router.post('/upload', upload.single('audio'), (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({
        success: false,
        message: 'No file uploaded',
      });
    }

    logger.info('File uploaded:', {
      originalName: req.file.originalname,
      filename: req.file.filename,
      size: req.file.size,
    });

    res.json({
      success: true,
      data: {
        file_path: req.file.filename,
        original_name: req.file.originalname,
        size: req.file.size,
      },
    });
  } catch (error) {
    logger.error('Upload error:', error);
    res.status(500).json({
      success: false,
      message: error.message,
    });
  }
});

router.post('/mix', async (req, res) => {
  const requestId = req.body?.project_id || 'unknown';

  try {
    const { valid, errors, value } = validateMixRequest(req.body);

    if (!valid) {
      return res.status(400).json({
        success: false,
        message: 'Validation failed',
        errors,
      });
    }

    logger.info('Received mix request:', {
      projectId: value.project_id,
      tracksCount: value.tracks.length,
      totalDuration: value.total_duration,
      activeRequests: grpcClient.getActiveCount(),
    });

    const startTime = Date.now();

    const response = await grpcClient.mixAudio(value);

    const processTime = (Date.now() - startTime) / 1000;

    if (response.status === 'success') {
      logger.info('Mix completed successfully:', {
        projectId: value.project_id,
        processTime,
        downloadUrl: response.download_url,
        format: response.output_format,
      });

      return res.json({
        success: true,
        data: {
          status: response.status,
          download_url: response.download_url,
          output_path: response.output_path,
          process_duration: response.process_duration,
          output_format: response.output_format || 'mp3',
        },
      });
    }

    logger.warn('Mix not successful:', {
      projectId: value.project_id,
      status: response.status,
      error: response.error_message,
    });

    const statusMap = {
      busy: 503,
      duplicate: 409,
      timeout: 504,
      failed: 500,
    };

    const httpStatus = statusMap[response.status] || 500;
    const retryAfter = response.status === 'busy' ? 'Retry-After' : null;

    if (retryAfter) {
      res.set('Retry-After', '10');
    }

    return res.status(httpStatus).json({
      success: false,
      status: response.status,
      message: response.error_message || 'Mixing failed',
      retryAfter: response.status === 'busy' ? 10 : null,
    });
  } catch (error) {
    logger.error('Mix request error:', {
      projectId: requestId,
      error: error.message,
      stack: error.stack,
    });

    return res.status(500).json({
      success: false,
      message: 'Internal server error',
    });
  }
});

router.get('/downloads/:filename', (req, res) => {
  try {
    const filename = req.params.filename;
    const filePath = path.join(config.output.dir, filename);

    if (!fs.existsSync(filePath)) {
      return res.status(404).json({
        success: false,
        message: 'File not found',
      });
    }

    res.download(filePath, (err) => {
      if (err) {
        logger.error('Download error:', err);
        res.status(500).json({
          success: false,
          message: 'Download failed',
        });
      }
    });
  } catch (error) {
    logger.error('Download error:', error);
    res.status(500).json({
      success: false,
      message: error.message,
    });
  }
});

router.get('/health', (req, res) => {
  res.json({
    success: true,
    data: {
      status: 'ok',
      service: 'audio-mixer-gateway',
    },
  });
});

export default router;
