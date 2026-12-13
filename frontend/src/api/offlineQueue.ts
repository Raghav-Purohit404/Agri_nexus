import type { Zone } from './types';

export interface PendingZoneSave { plotId: string; zones: Zone[] }
const KEY = 'farm-twin-zone-save-queue';

function storage(): Storage | undefined {
  return typeof window === 'undefined' ? undefined : window.sessionStorage;
}

export function getZoneSaveQueue(): PendingZoneSave[] {
  const value = storage()?.getItem(KEY);
  if (!value) return [];
  try {
    const decoded: unknown = JSON.parse(value);
    if (!Array.isArray(decoded)) return [];
    return decoded.filter((row): row is PendingZoneSave => !!row && typeof row.plotId === 'string' && Array.isArray(row.zones));
  } catch {
    storage()?.removeItem(KEY);
    return [];
  }
}

export function enqueueZoneSave(entry: PendingZoneSave): void {
  const current = getZoneSaveQueue().filter(row => row.plotId !== entry.plotId);
  storage()?.setItem(KEY, JSON.stringify([...current, entry]));
}

export async function replayZoneSaveQueue(save: (plotId: string, zones: Zone[]) => Promise<unknown>): Promise<void> {
  const current = getZoneSaveQueue();
  const failed: PendingZoneSave[] = [];
  for (const row of current) {
    try { await save(row.plotId, row.zones); }
    catch { failed.push(row); }
  }
  if (failed.length) storage()?.setItem(KEY, JSON.stringify(failed));
  else storage()?.removeItem(KEY);
}
