import { afterEach, describe, expect, it, vi } from 'vitest';
import { createFarm, createPlot, uploadDocuments } from '../../src/api/client';

describe('farm and plot onboarding API', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('creates a farm with the supplied location and keeps the service response', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ id: 'farm-1' }), { status: 201, headers: { 'Content-Type': 'application/json' } }));
    vi.stubGlobal('fetch', fetchMock);
    const payload = { name: 'North field', country_iso: 'IN', region_code: 'IN-RJ', reference_point: [73.0243, 26.2389] as [number, number] };
    await expect(createFarm('token', payload)).resolves.toEqual({ id: 'farm-1' });
    expect(fetchMock).toHaveBeenCalledWith(expect.stringMatching(/\/properties$/), expect.objectContaining({
      method: 'POST', headers: expect.objectContaining({ Authorization: 'Bearer token' }), body: JSON.stringify(payload),
    }));
  });

  it('creates a plot from caller supplied GeoJSON without deriving geometry', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ id: 'plot-1' }), { status: 201, headers: { 'Content-Type': 'application/json' } }));
    vi.stubGlobal('fetch', fetchMock);
    const geometry = { type: 'Polygon', coordinates: [[[73, 26], [73.001, 26], [73.001, 26.001], [73, 26.001], [73, 26]]] };
    const payload = { name: 'North bed', geometry, eligible_uses: ['CROPLAND', 'FALLOW'] };
    await expect(createPlot('token', 'farm/1', payload)).resolves.toEqual({ id: 'plot-1' });
    expect(fetchMock).toHaveBeenCalledWith(expect.stringMatching(/\/properties\/farm%2F1\/plots$/), expect.objectContaining({
      method: 'POST', body: JSON.stringify(payload),
    }));
  });

  it('uploads separate files with per-file category and plot metadata as multipart form data', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ documents: [] }), { status: 202, headers: { 'Content-Type': 'application/json' } }));
    vi.stubGlobal('fetch', fetchMock);
    const first = new File(['ph,7.1'], 'soil.csv', { type: 'text/csv' });
    const second = new File(['rain,2'], 'weather.csv', { type: 'text/csv' });
    await uploadDocuments('token', [
      { file: first, category: 'soil_report', property_id: 'farm-1', plot_id: 'plot-1', source: 'lab' },
      { file: second, category: 'weather_climate', property_id: 'farm-1', source: 'station' },
    ]);
    const [, init] = fetchMock.mock.calls[0]!;
    expect(init?.method).toBe('POST');
    expect(new Headers(init?.headers).get('Authorization')).toBe('Bearer token');
    expect(new Headers(init?.headers).has('Content-Type')).toBe(false);
    const form = init?.body as FormData;
    expect(form.getAll('files')).toHaveLength(2);
    expect(JSON.parse(String(form.get('metadata')))).toEqual([
      { category: 'soil_report', property_id: 'farm-1', plot_id: 'plot-1', source: 'lab' },
      { category: 'weather_climate', property_id: 'farm-1', source: 'station' },
    ]);
  });
});
