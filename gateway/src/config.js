import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

dotenv.config({ path: path.resolve(__dirname, '../.env') });

export const config = {
  port: parseInt(process.env.PORT || '3001', 10),
  grpc: {
    host: process.env.GRPC_PROCESSOR_HOST || 'localhost',
    port: parseInt(process.env.GRPC_PROCESSOR_PORT || '50051', 10),
    timeout: parseInt(process.env.GRPC_TIMEOUT || '180000', 10),
  },
  mix: {
    maxConcurrent: parseInt(process.env.MAX_CONCURRENT_MIXES || '4', 10),
  },
  upload: {
    dir: path.resolve(__dirname, '../../processor/audio_uploads'),
    maxSize: parseInt(process.env.MAX_UPLOAD_SIZE || '52428800', 10),
  },
  output: {
    dir: path.resolve(__dirname, '../../processor/output'),
  },
  cors: {
    origin: ['http://localhost:5173', 'http://localhost:5174', 'http://localhost:3000'],
    credentials: true,
  },
};
