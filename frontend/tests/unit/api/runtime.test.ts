import { describe, expect, it } from 'vitest';
import { isApiJson, parseOptimizationResult, readApiJson } from '../../../src/api/runtime';

describe('OpenAPI JSON runtime checks', () => {
  it('accepts recursive JSON response values and rejects non-finite numbers', () => {
    expect(isApiJson({ rows: [1, 'two', null, true] })).toBe(true);
    expect(isApiJson(Number.NaN)).toBe(false);
  });

  it('rejects non-JSON content types and malformed JSON', async () => {
    await expect(readApiJson(new Response('<html>', { headers: { 'content-type': 'text/html' } })))
      .rejects.toThrow('Expected a JSON API response');
    await expect(readApiJson(new Response('{', { headers: { 'content-type': 'application/json' } })))
      .rejects.toThrow('invalid JSON');
  });

  it('validates required optimization response fields', () => {
    expect(() => parseOptimizationResult({ wrong: true })).toThrow('required fields or types');
    expect(() => parseOptimizationResult({
      jobId: 'j1', status: 'done', plots: [], drivers: [], warnings: [], fidelityFlags: [],
      property: {}, stability: {},
    })).not.toThrow();
  });
});
