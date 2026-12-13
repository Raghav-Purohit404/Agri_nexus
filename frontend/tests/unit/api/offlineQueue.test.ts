import { beforeEach, describe, expect, it, vi } from 'vitest';
import { saveZones } from '../../../src/api/client';
import { enqueueZoneSave, getZoneSaveQueue, replayZoneSaveQueue } from '../../../src/api/offlineQueue';

beforeEach(() => { sessionStorage.clear(); vi.restoreAllMocks(); });

describe('zone save offline queue', () => {
  it('replaces older unsent edits for a plot and stores no token', () => {
    enqueueZoneSave({ plotId: 'plot-a', zones: [{ id: 'first', kind: 'fallow', irrigation: { kind: 'none' }, geometryFt: [] }] });
    enqueueZoneSave({ plotId: 'plot-a', zones: [{ id: 'latest', kind: 'fallow', irrigation: { kind: 'none' }, geometryFt: [] }] });
    expect(getZoneSaveQueue()).toEqual([{ plotId: 'plot-a', zones: [{ id: 'latest', kind: 'fallow', irrigation: { kind: 'none' }, geometryFt: [] }] }]);
    expect(sessionStorage.getItem('farm-twin-zone-save-queue')).not.toContain('token');
  });

  it('queues network failures and syncs only after explicit replay', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')));
    const status = await saveZones('secret-token', 'plot-offline', { plotId: 'plot-offline', zones: [] });
    expect(status).toBe('queued');
    expect(getZoneSaveQueue().map(row => row.plotId)).toEqual(['plot-offline']);
    const save = vi.fn().mockResolvedValue(undefined);
    await replayZoneSaveQueue(save);
    expect(save).toHaveBeenCalledWith('plot-offline', []);
    expect(getZoneSaveQueue()).toEqual([]);
  });

  it('keeps failed records and removes only successfully replayed records', async () => {
    enqueueZoneSave({ plotId: 'ok', zones: [] });
    enqueueZoneSave({ plotId: 'offline', zones: [] });
    await replayZoneSaveQueue(async plotId => { if (plotId === 'offline') throw new Error('offline'); });
    expect(getZoneSaveQueue().map(row => row.plotId)).toEqual(['offline']);
  });
});
