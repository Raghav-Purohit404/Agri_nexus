import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { DocumentUploadPanel } from '../../src/components/DocumentUploadPanel';

const api = vi.hoisted(() => ({ listDocuments: vi.fn(), uploadDocuments: vi.fn(), recordPrivacyConsent: vi.fn() }));
vi.mock('../../src/api/client', () => api);

describe('DocumentUploadPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks(); api.listDocuments.mockResolvedValue([]); api.uploadDocuments.mockResolvedValue([]); api.recordPrivacyConsent.mockResolvedValue(undefined);
  });
  afterEach(cleanup);

  it('uploads mixed categories with separate plot and source metadata in one batch', async () => {
    api.uploadDocuments.mockResolvedValue([{ id: 'document-1', duplicate: false }, { id: 'document-2', duplicate: false }]);
    render(<DocumentUploadPanel token="token" propertyId="property-1" plots={[{ id: 'plot-1', name: 'North bed' }]}/>);
    const files = [new File(['soil'], 'soil.csv', { type: 'text/csv' }), new File(['rain'], 'rain.csv', { type: 'text/csv' })];
    fireEvent.change(screen.getByLabelText('Add several files'), { target: { files } });
    fireEvent.change(screen.getByLabelText('Category for soil.csv'), { target: { value: 'soil_report' } });
    fireEvent.change(screen.getByLabelText('Plot for soil.csv'), { target: { value: 'plot-1' } });
    fireEvent.change(screen.getByLabelText('Source for soil.csv'), { target: { value: 'Local laboratory' } });
    fireEvent.change(screen.getByLabelText('Category for rain.csv'), { target: { value: 'weather_climate' } });
    fireEvent.click(screen.getByLabelText(/I consent to storing and parsing/));
    await waitFor(() => expect(api.recordPrivacyConsent).toHaveBeenCalledWith('token', 'farm_document_processing', true));
    fireEvent.click(screen.getByRole('button', { name: 'Upload batch' }));
    await waitFor(() => expect(api.uploadDocuments).toHaveBeenCalledWith('token', [
      expect.objectContaining({ file: files[0], category: 'soil_report', property_id: 'property-1', plot_id: 'plot-1', source: 'Local laboratory' }),
      expect.objectContaining({ file: files[1], category: 'weather_climate', property_id: 'property-1' }),
    ]));
    expect(await screen.findByRole('status')).toHaveTextContent('2 files stored. 0 duplicates identified. Parsing and validation review are pending');
  });

  it('requires explicit categories and preserves the queue on upload errors', async () => {
    api.uploadDocuments.mockRejectedValue(new Error('batch rejected'));
    render(<DocumentUploadPanel token="token" propertyId="property-1" plots={[]}/>);
    fireEvent.change(screen.getByLabelText('Add several files'), { target: { files: [new File(['x'], 'record.txt', { type: 'text/plain' })] } });
    fireEvent.click(screen.getByRole('button', { name: 'Upload batch' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Choose a category for every file');
    expect(api.uploadDocuments).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText('Category for record.txt'), { target: { value: 'other' } });
    fireEvent.click(screen.getByLabelText(/I consent to storing and parsing/));
    await waitFor(() => expect(api.recordPrivacyConsent).toHaveBeenCalledWith('token', 'farm_document_processing', true));
    fireEvent.click(screen.getByRole('button', { name: 'Upload batch' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('batch rejected');
    expect(screen.getByText('record.txt')).toBeInTheDocument();
  });
});
