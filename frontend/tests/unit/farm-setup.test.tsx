import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { FarmSetup } from '../../src/components/FarmSetup';

const api = vi.hoisted(() => ({
  listFarms: vi.fn(), listPlots: vi.fn(), createFarm: vi.fn(), createPlot: vi.fn(), updatePlot: vi.fn(), listDocuments: vi.fn(), uploadDocuments: vi.fn(),
}));
vi.mock('../../src/api/client', () => api);

describe('FarmSetup', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
    api.listFarms.mockResolvedValue([{ id: 'farm-1', name: 'Pilot farm' }]);
    api.listPlots.mockResolvedValue([]);
    api.createFarm.mockResolvedValue({ id: 'farm-2', name: 'New farm' });
    api.createPlot.mockResolvedValue({ id: 'plot-2', name: 'Bed 2' });
    api.updatePlot.mockResolvedValue({ id: 'plot-1', name: 'Renamed plot' });
    api.listDocuments.mockResolvedValue([]); api.uploadDocuments.mockResolvedValue([]);
  });
  afterEach(cleanup);

  it('restores an unfinished farm and plot form after remount', async () => {
    render(<FarmSetup token="token" onClose={() => undefined}/>);
    await screen.findByRole('option', { name: 'Pilot farm' });
    fireEvent.change(screen.getByLabelText('Farm name'), { target: { value: 'Draft farm' } });
    fireEvent.change(screen.getByLabelText('Plot name or identifier'), { target: { value: 'Draft plot' } });
    await waitFor(() => expect(localStorage.getItem('farm-twin.setup-draft.v1')).toContain('Draft plot'));
    cleanup();
    render(<FarmSetup token="token" onClose={() => undefined}/>);
    expect(await screen.findByLabelText('Farm name')).toHaveValue('Draft farm');
    expect(screen.getByLabelText('Plot name or identifier')).toHaveValue('Draft plot');
  });

  it('loads real farm records and saves a user-entered location', async () => {
    render(<FarmSetup token="token" onClose={() => undefined}/>);
    expect(await screen.findByRole('option', { name: 'Pilot farm' })).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Farm name'), { target: { value: 'East farm' } });
    fireEvent.change(screen.getByLabelText('Reference longitude'), { target: { value: '73.02' } });
    fireEvent.change(screen.getByLabelText('Reference latitude'), { target: { value: '26.23' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save farm' }));
    await waitFor(() => expect(api.createFarm).toHaveBeenCalledWith('token', expect.objectContaining({
      name: 'East farm', country_iso: 'IN', reference_point: [73.02, 26.23],
    })));
  });

  it('rejects non-Polygon geometry before calling the backend', async () => {
    render(<FarmSetup token="token" onClose={() => undefined}/>);
    await screen.findByRole('option', { name: 'Pilot farm' });
    fireEvent.change(screen.getByLabelText('Plot name or identifier'), { target: { value: 'North bed' } });
    fireEvent.change(screen.getByLabelText('Boundary GeoJSON'), { target: { value: '{"type":"Point","coordinates":[73,26]}' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save plot' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('must be a GeoJSON Polygon');
    expect(api.createPlot).not.toHaveBeenCalled();
  });

  it('edits an existing plot by sending its caller-supplied geometry to the API', async () => {
    api.listPlots.mockResolvedValue([{ id: 'plot-1', name: 'Bed 1', geometry: { type: 'Polygon', coordinates: [[[73, 26], [73.001, 26], [73.001, 26.001], [73, 26.001], [73, 26]]] } }]);
    render(<FarmSetup token="token" onClose={() => undefined}/>);
    await screen.findByRole('button', { name: 'Edit plot' });
    fireEvent.click(screen.getByRole('button', { name: 'Edit plot' }));
    fireEvent.change(screen.getByLabelText('Plot name or identifier'), { target: { value: 'Renamed plot' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save plot changes' }));
    await waitFor(() => expect(api.updatePlot).toHaveBeenCalledWith('token', 'plot-1', expect.objectContaining({ name: 'Renamed plot', geometry: expect.objectContaining({ type: 'Polygon' }) })));
  });
});
