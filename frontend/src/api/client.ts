import type { Layout, PlotDTO } from './types';
import { readApiJson } from './runtime';
import { enqueueZoneSave, replayZoneSaveQueue } from './offlineQueue';

const base = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? 'http://127.0.0.1:8000/api/v1';

async function request(path: string, token: string, init: RequestInit = {}) {
  const multipart = typeof FormData !== 'undefined' && init.body instanceof FormData;
  const response = await fetch(`${base}${path}`, {
    ...init,
    headers: { Authorization: `Bearer ${token}`, ...(init.body && !multipart ? { 'Content-Type': 'application/json' } : {}), ...init.headers },
  });
  if (!response.ok) {
    let detail = `API request returned ${response.status}`;
    try {
      const data = await response.json() as { detail?: string };
      if (data.detail) detail = data.detail;
    } catch { /* retain status message */ }
    throw new Error(detail);
  }
  return readApiJson(response);
}

export type DocumentCategory = 'soil_report'|'weather_climate'|'crop_cultivation'|'irrigation_water'|'groundwater_quality'|'farm_gis'|'satellite_remote_sensing'|'solar_energy'|'machinery_infrastructure'|'market_economics'|'sensor_iot'|'other';

export async function submitResearch(token: string, study: string, seed: number, key: string, mode: 'smoke'|'development'|'benchmark' = 'smoke'): Promise<Record<string, unknown>> {
  const result = await request('/research/runs', token, {method:'POST', headers:{'Idempotency-Key':key},
    body:JSON.stringify({study, seed, mode})});
  return result as Record<string, unknown>;
}

export async function researchStatus(token: string, job: string): Promise<Record<string, unknown>> {
  return await request(`/research/runs/${encodeURIComponent(job)}`, token) as Record<string, unknown>;
}
export interface DocumentUploadInput {
  file: File; category: DocumentCategory; property_id: string; plot_id?: string;
  source?: string; observation_start?: string; observation_end?: string;
}

export async function uploadDocuments(token: string, entries: DocumentUploadInput[]): Promise<Record<string, unknown>[]> {
  const form = new FormData();
  for (const entry of entries) form.append('files', entry.file, entry.file.name);
  form.append('metadata', JSON.stringify(entries.map(({ file: _file, ...metadata }) => metadata)));
  const result = await request('/uploads/documents', token, { method: 'POST', body: form });
  if (!result || Array.isArray(result) || typeof result !== 'object' || !Array.isArray(result.documents)) throw new Error('Invalid document upload response.');
  return result.documents as Record<string, unknown>[];
}

export async function listDocuments(token: string, propertyId: string): Promise<Record<string, unknown>[]> {
  const result = await request(`/properties/${encodeURIComponent(propertyId)}/documents`, token);
  if (!result || Array.isArray(result) || typeof result !== 'object' || !Array.isArray(result.documents)) throw new Error('Invalid property documents response.');
  return result.documents as Record<string, unknown>[];
}

export async function parseDocument(token: string, documentId: string): Promise<Record<string, unknown>> {
  const result = await request(`/documents/${encodeURIComponent(documentId)}/parse`, token, { method: 'POST', body: '{}' });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid document parser response.');
  return result as Record<string, unknown>;
}
export async function confirmDocument(token: string, documentId: string, confirmations: Record<string, unknown>[]): Promise<Record<string, unknown>> {
  const result = await request(`/documents/${encodeURIComponent(documentId)}/confirm`, token, { method: 'POST', body: JSON.stringify({ confirmations }) });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid document confirmation response.');
  return result as Record<string, unknown>;
}
export async function deleteDocument(token: string, documentId: string): Promise<void> {
  await request(`/documents/${encodeURIComponent(documentId)}`, token, { method: 'DELETE' });
}
export async function recordPrivacyConsent(token: string, purpose: string, granted: boolean): Promise<void> {
  await request('/privacy/consent', token, { method: 'POST', body: JSON.stringify({ purpose, granted }) });
}
export async function exportPrivacyData(token: string): Promise<Record<string, unknown>> {
  const result = await request('/privacy/export', token);
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid privacy export.');
  return result as Record<string, unknown>;
}
export async function deletePrivacyData(token: string): Promise<void> {
  await request('/privacy/data', token, { method: 'DELETE' });
}

export interface FarmCreatePayload {
  name: string;
  country_iso: string;
  region_code?: string;
  reference_point: [number, number];
}

export async function listFarms(token: string): Promise<Record<string, unknown>[]> {
  const result = await request('/properties', token);
  if (!Array.isArray(result)) throw new Error('The backend returned an invalid farms response.');
  return result as Record<string, unknown>[];
}

export async function listPlots(token: string, propertyId: string): Promise<Record<string, unknown>[]> {
  const result = await request(`/properties/${encodeURIComponent(propertyId)}/plots`, token);
  if (!Array.isArray(result)) throw new Error('The backend returned an invalid plots response.');
  return result as Record<string, unknown>[];
}

export async function createFarm(token: string, payload: FarmCreatePayload): Promise<Record<string, unknown>> {
  const result = await request('/properties', token, { method: 'POST', body: JSON.stringify(payload) });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid farm creation response.');
  return result as Record<string, unknown>;
}

export async function createPlot(token: string, propertyId: string, payload: Record<string, unknown>): Promise<Record<string, unknown>> {
  const result = await request(`/properties/${encodeURIComponent(propertyId)}/plots`, token, { method: 'POST', body: JSON.stringify(payload) });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid plot creation response.');
  return result as Record<string, unknown>;
}

export async function updatePlot(token: string, plotId: string, payload: Record<string, unknown>): Promise<Record<string, unknown>> {
  const result = await request(`/plots/${encodeURIComponent(plotId)}`, token, { method: 'PUT', body: JSON.stringify(payload) });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid plot update response.');
  return result as Record<string, unknown>;
}

export async function loginDemo(username: string, password: string): Promise<string> {
  const response = await fetch(`${base}/auth/demo-login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });
  if (!response.ok) throw new Error(response.status === 401 ? 'Invalid demo username or password.' : `Login failed (${response.status}).`);
  const body = await readApiJson(response);
  if (!body || Array.isArray(body) || typeof body !== 'object' || typeof body.access_token !== 'string') {
    throw new Error('Login response did not include an access token.');
  }
  return body.access_token;
}

export function plotDto(row: Record<string, unknown>): PlotDTO {
  const geometry = row.geometry;
  if (!geometry || typeof geometry !== 'object' || Array.isArray(geometry) || !('coordinates' in geometry)) {
    throw new Error('The backend plot response has no polygon geometry.');
  }
  const polygon = (geometry as { coordinates: number[][][] }).coordinates[0];
  if (!polygon || polygon.length < 4 || typeof row.area_m2 !== 'number') throw new Error('The backend plot geometry is incomplete.');
  const points = polygon.slice(0, -1).map(([longitude, latitude]) => [longitude!, latitude!] as const);
  const origin = points.reduce(([x, y], [lon, lat]) => [x + lon / points.length, y + lat / points.length], [0, 0] as [number, number]);
  const latitudeScale = Math.cos(origin[1] * Math.PI / 180);
  const boundaryFt = points.map(([lon, lat]) => [
    (lon - origin[0]) * 111_320 * latitudeScale * 3.280839895,
    (lat - origin[1]) * 110_574 * 3.280839895,
  ] as [number, number]);
  const areaSqft = row.area_m2 * 10.763910416709722;
  return {
    id: String(row.id), name: String(row.name).replace(/^DEMO\s+/, ''), boundaryFt, areaSqft,
    eligibleUses: ['crop', 'fallow'],
    soilSummary: { evidence: String((row.metadata as Record<string, unknown> | undefined)?.must_show ?? 'DEMO DATA') },
  };
}

export async function loadWorkspace(token: string): Promise<{ plots: PlotDTO[]; layouts: Record<string, Layout>; providerStatus: Record<string, string> }> {
  const [propertiesValue, readyValue] = await Promise.all([
    request('/properties', token),
    fetch(base.replace(/\/api\/v1\/?$/, '') + '/ready').then(async response => {
      if (!response.ok) throw new Error(`/ready returned ${response.status}`);
      return readApiJson(response);
    }),
  ]);
  if (!Array.isArray(propertiesValue) || propertiesValue.length === 0) throw new Error('No properties are available for this account.');
  const propertyId = String((propertiesValue[0] as Record<string, unknown>).id);
  const plotsValue = await request(`/properties/${encodeURIComponent(propertyId)}/plots`, token);
  if (!Array.isArray(plotsValue)) throw new Error('The backend returned an invalid plots response.');
  const plots = plotsValue.map((row) => plotDto(row as Record<string, unknown>));
  const layouts: Record<string, Layout> = {};
  await Promise.all(plots.map(async plot => {
    const zonesValue = await request(`/plots/${encodeURIComponent(plot.id)}/zones`, token);
    const zones = zonesValue && !Array.isArray(zonesValue) && typeof zonesValue === 'object' && Array.isArray(zonesValue.zones)
      ? zonesValue.zones as unknown as Layout['zones'] : [];
    layouts[plot.id] = { plotId: plot.id, zones };
  }));
  const providerStatus = readyValue && !Array.isArray(readyValue) && typeof readyValue === 'object' && readyValue.providers && typeof readyValue.providers === 'object'
    ? Object.fromEntries(Object.entries(readyValue.providers).map(([key, value]) => [key, String(value)])) : {};
  return { plots, layouts, providerStatus };
}

async function putZones(token: string, plotId: string, zones: Layout['zones']): Promise<void> {
  await request(`/plots/${encodeURIComponent(plotId)}/zones`, token, {
    method: 'PUT', body: JSON.stringify({ zones }),
  });
}

export async function saveZones(token: string, plotId: string, layout: Layout): Promise<'saved' | 'queued'> {
  try {
    await putZones(token, plotId, layout.zones);
    return 'saved';
  } catch (error) {
    const offline = typeof navigator !== 'undefined' && navigator.onLine === false;
    if (offline || error instanceof TypeError) {
      enqueueZoneSave({ plotId, zones: layout.zones });
      return 'queued';
    }
    throw error;
  }
}

export async function flushZoneSaveQueue(token: string): Promise<void> {
  await replayZoneSaveQueue((plotId, zones) => putZones(token, plotId, zones));
}

export async function evaluatePlot(token: string, plotId: string): Promise<Record<string, unknown>> {
  const result = await request('/evaluate', token, { method: 'POST', body: JSON.stringify({ plot_id: plotId }) });
  if (!result || Array.isArray(result) || typeof result !== 'object') throw new Error('Invalid plot evaluation response.');
  return result as Record<string, unknown>;
}

export async function researchWorkspaceRequest(token:string, kind:string, body:unknown, key:string):Promise<Record<string,unknown>> {
  const result = await request('/research/'+kind,token,{method:'POST',body:JSON.stringify(body),
    headers:{'Idempotency-Key':key}});
  if (!result || Array.isArray(result) || typeof result!=='object') throw new Error('Invalid research response.');
  return result as Record<string,unknown>;
}

export async function researchExecutionStatus(token:string, id:string):Promise<Record<string,unknown>> {
  return await request('/research/executions/'+encodeURIComponent(id),token) as Record<string,unknown>;
}
