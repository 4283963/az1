import grpc from '@grpc/grpc-js';
import protoLoader from '@grpc/proto-loader';
import path from 'path';
import { fileURLToPath } from 'url';
import { config } from './config.js';
import { logger } from './logger.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PROTO_PATH = path.resolve(__dirname, '../../proto/audio_mixer.proto');

class GrpcClient {
  constructor() {
    this.client = null;
    this._activeProjects = new Set();
    this._pendingRequests = new Map();
    this.connect();
  }

  connect() {
    try {
      const packageDefinition = protoLoader.loadSync(PROTO_PATH, {
        keepCase: true,
        longs: String,
        enums: String,
        defaults: true,
        oneofs: true,
      });

      const protoDescriptor = grpc.loadPackageDefinition(packageDefinition);
      const { audiomixer } = protoDescriptor;

      const address = `${config.grpc.host}:${config.grpc.port}`;
      this.client = new audiomixer.AudioMixerService(
        address,
        grpc.credentials.createInsecure(),
        {
          'grpc.max_receive_message_length': 100 * 1024 * 1024,
          'grpc.max_send_message_length': 100 * 1024 * 1024,
          'grpc.keepalive_time_ms': 30000,
          'grpc.keepalive_timeout_ms': 5000,
        }
      );

      logger.info(`gRPC client connected to ${address}`);
    } catch (error) {
      logger.error('Failed to create gRPC client:', error);
      throw error;
    }
  }

  isProjectProcessing(projectId) {
    return this._activeProjects.has(projectId);
  }

  mixAudio(request) {
    const projectId = request.project_id;

    if (this._activeProjects.has(projectId)) {
      logger.warn(`[gRPC] Duplicate request rejected - project ${projectId} already active`);
      return Promise.resolve({
        status: 'failed',
        error_message: 'Project is already being processed. Please wait.',
      });
    }

    if (this._pendingRequests.size >= config.mix.maxConcurrent) {
      logger.warn(`[gRPC] Too many concurrent requests - current: ${this._pendingRequests.size}`);
      return Promise.resolve({
        status: 'busy',
        error_message: 'Server is busy. Please try again in a moment.',
      });
    }

    this._activeProjects.add(projectId);

    return new Promise((resolve, reject) => {
      if (!this.client) {
        this._activeProjects.delete(projectId);
        return reject(new Error('gRPC client not initialized'));
      }

      const grpcRequest = {
        ...request,
        tracks: request.tracks.map((track) => ({
          ...track,
          type: track.type,
        })),
      };

      const deadline = new Date(Date.now() + config.grpc.timeout);
      const call = this.client.MixAudio(grpcRequest, { deadline }, (error, response) => {
        this._activeProjects.delete(projectId);
        this._pendingRequests.delete(projectId);

        if (error) {
          logger.error('[gRPC] MixAudio error:', {
            project: projectId,
            code: error.code,
            message: error.message,
            details: error.details,
          });

          if (error.code === grpc.status.DEADLINE_EXCEEDED) {
            return resolve({
              status: 'timeout',
              error_message: 'Processing timed out. Please try again.',
            });
          }

          if (error.code === grpc.status.RESOURCE_EXHAUSTED) {
            return resolve({
              status: 'busy',
              error_message: error.details || 'Server is busy. Please try again later.',
            });
          }

          if (error.code === grpc.status.ALREADY_EXISTS) {
            return resolve({
              status: 'duplicate',
              error_message: error.details || 'Project is already being processed.',
            });
          }

          return resolve({
            status: 'failed',
            error_message: error.message || 'Processing failed',
          });
        }

        resolve(response);
      });

      this._pendingRequests.set(projectId, call);
    });
  }

  cancelMix(projectId) {
    const call = this._pendingRequests.get(projectId);
    if (call) {
      call.cancel();
      this._pendingRequests.delete(projectId);
      this._activeProjects.delete(projectId);
      logger.info(`[gRPC] Cancelled mix for project ${projectId}`);
    }
  }

  getActiveCount() {
    return this._activeProjects.size;
  }
}

export const grpcClient = new GrpcClient();
