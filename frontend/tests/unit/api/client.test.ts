import { describe, expect, it } from 'vitest';
import { plotDto } from '../../../src/api/client';

describe('PostGIS plot DTO mapping', () => {
  it('uses returned areas and polygon geometry while retaining the demo provenance label', () => {
    const plot = plotDto({
      id: 'plot-123', name: 'DEMO Plot A (800 sqft)', area_m2: 74.322432,
      eligible_uses: ['CROPLAND', 'FALLOW'],
      geometry: { type: 'Polygon', coordinates: [[[73, 26], [73.00009, 26], [73.00009, 26.00008], [73, 26.00008], [73, 26]]] },
      metadata: { must_show: 'DEMO DATA — illustrative geometry; not surveyed' },
    });
    expect(plot.id).toBe('plot-123');
    expect(plot.name).toBe('Plot A (800 sqft)');
    expect(plot.areaSqft).toBeCloseTo(800, 6);
    expect(plot.boundaryFt).toHaveLength(4);
    expect(plot.soilSummary?.evidence).toContain('DEMO DATA');
  });

  it('rejects missing polygon geometry instead of substituting a fixture', () => {
    expect(() => plotDto({ id: 'plot-broken', area_m2: 1 })).toThrow('no polygon geometry');
  });
});
