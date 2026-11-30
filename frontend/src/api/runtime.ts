import type { ApiJson } from './generated';

export function isApiJson(value: unknown): value is ApiJson {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return true;
  if (typeof value === 'number') return Number.isFinite(value);
  if (Array.isArray(value)) return value.every(isApiJson);
  if (typeof value === 'object') return Object.values(value).every(isApiJson);
  return false;
}

export async function readApiJson(response: Response): Promise<ApiJson> {
  const contentType = response.headers.get('content-type') ?? '';
  if (!contentType.toLowerCase().includes('application/json')) {
    throw new Error(`Expected a JSON API response, received ${contentType || 'no content type'}`);
  }
  let value: unknown;
  try {
    value = await response.json();
  } catch {
    throw new Error('API returned invalid JSON');
  }
  if (!isApiJson(value)) throw new Error('API response contains a value outside the JSON contract');
  return value;
}

export function parseOptimizationResult(value: ApiJson): import('./types').OptimizationResult {
  if (!value || Array.isArray(value) || typeof value !== 'object') throw new Error('Invalid optimization response: expected object');
  const result = value as Record<string, ApiJson>;
  if (typeof result.jobId !== 'string' || !['queued', 'running', 'done', 'failed'].includes(String(result.status)) ||
      !Array.isArray(result.plots) || !Array.isArray(result.drivers) || !Array.isArray(result.warnings) ||
      !Array.isArray(result.fidelityFlags) || !result.property || typeof result.property !== 'object' || Array.isArray(result.property) ||
      !result.stability || typeof result.stability !== 'object' || Array.isArray(result.stability)) {
    throw new Error('Invalid optimization response: required fields or types are missing');
  }
  return value as unknown as import('./types').OptimizationResult;
}
