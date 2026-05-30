import express from 'express';
import cors from 'cors';
import { config } from './config.js';
import { logger } from './logger.js';
import router from './routes.js';

const app = express();

app.use(cors(config.cors));
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

app.use((req, res, next) => {
  logger.info(`${req.method} ${req.path}`, {
    ip: req.ip,
    userAgent: req.get('User-Agent'),
  });
  next();
});

app.use('/api', router);

app.use((err, req, res, next) => {
  logger.error('Unhandled error:', err);
  res.status(err.status || 500).json({
    success: false,
    message: err.message || 'Internal server error',
  });
});

app.use((req, res) => {
  res.status(404).json({
    success: false,
    message: 'Not found',
  });
});

app.listen(config.port, () => {
  logger.info(`Gateway server running on http://localhost:${config.port}`);
  logger.info(`Health check: http://localhost:${config.port}/api/health`);
});
