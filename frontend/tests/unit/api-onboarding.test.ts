import { afterEach, describe, expect, it, vi } from 'vitest';
import { createFarm, createPlot } from '../../src/api/client';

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
});
