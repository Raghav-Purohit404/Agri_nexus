import { useEffect, useState } from 'react';
import { listDocuments, uploadDocuments, type DocumentCategory, type DocumentUploadInput } from '../api/client';

const categories: { value: DocumentCategory; label: string }[] = [
  { value: 'soil_report', label: 'Soil reports and lab results' },
  { value: 'weather_climate', label: 'Weather and climate records' },
  { value: 'crop_cultivation', label: 'Crop and cultivation records' },
  { value: 'irrigation_water', label: 'Irrigation and water availability' },
  { value: 'groundwater_quality', label: 'Groundwater and water quality' },
  { value: 'farm_gis', label: 'Farm boundaries and GIS' },
  { value: 'satellite_remote_sensing', label: 'Satellite and remote sensing' },
  { value: 'solar_energy', label: 'Solar and energy infrastructure' },
  { value: 'machinery_infrastructure', label: 'Machinery and infrastructure' },
  { value: 'market_economics', label: 'Market and economic data' },
  { value: 'sensor_iot', label: 'Sensor and IoT telemetry' },
  { value: 'other', label: 'Other supporting documents' },
];
type PlotOption = { id: string; name: string };
type QueueItem = { key: number; file: File; category: DocumentCategory | ''; plotId: string; source: string; start: string; end: string };

export function DocumentUploadPanel({ token, propertyId, plots }: { token: string; propertyId: string; plots: PlotOption[] }) {
  const [queue, setQueue] = useState<QueueItem[]>([]);
  const [documents, setDocuments] = useState<Record<string, unknown>[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [nextKey, setNextKey] = useState(0);

  async function refresh() { setDocuments(await listDocuments(token, propertyId)); }
  useEffect(() => { void refresh().catch(reason => setError(message(reason))); }, [token, propertyId]);

  function addFiles(files: FileList | null) {
    if (!files) return;
    const added = Array.from(files).map((file, index) => ({ key: nextKey + index, file, category: '' as const, plotId: '', source: '', start: '', end: '' }));
    setNextKey(nextKey + added.length); setQueue(current => [...current, ...added]); setError(''); setNotice('');
  }

  function update(key: number, field: 'category' | 'plotId' | 'source' | 'start' | 'end', value: string) {
    setQueue(current => current.map(item => item.key === key ? { ...item, [field]: value } : item));
  }

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setNotice('');
    if (!queue.length) { setError('Choose one or more files first.'); return; }
    if (queue.some(item => !item.category)) { setError('Choose a category for every file. The system does not guess document types.'); return; }
    if (queue.some(item => item.start && item.end && item.start > item.end)) { setError('An observation start date is after its end date.'); return; }
    setBusy(true);
    try {
      const entries: DocumentUploadInput[] = queue.map(item => ({
        file: item.file, category: item.category as DocumentCategory, property_id: propertyId,
        ...(item.plotId ? { plot_id: item.plotId } : {}), ...(item.source ? { source: item.source } : {}),
        ...(item.start ? { observation_start: item.start } : {}), ...(item.end ? { observation_end: item.end } : {}),
      }));
      const saved = await uploadDocuments(token, entries);
      setQueue([]); await refresh();
      const duplicates = saved.filter(item => item.duplicate === true).length;
      setNotice(`${saved.length} file${saved.length === 1 ? '' : 's'} stored. ${duplicates} duplicate${duplicates === 1 ? '' : 's'} identified. Parsing and validation review are pending.`);
    } catch (reason) { setError(message(reason)); } finally { setBusy(false); }
  }

  return <section className="document-panel" aria-labelledby="documents-title">
    <div className="panel-title"><div><span className="eyebrow">FARM AND PLOT DATA</span><h3 id="documents-title">Documents and uploads</h3></div><span>{documents.length} saved</span></div>
    <p className="helper">Files are stored with their selected category, farm, optional plot, source, and observation dates. Automatic classification and scientific parsing are not configured; every saved item stays pending review.</p>
    <form onSubmit={submit}>
      <label className="field-label" htmlFor="document-files">Add several files</label>
      <input id="document-files" type="file" multiple accept=".pdf,.csv,.txt,.json,.geojson,.zip" onChange={event=>{addFiles(event.target.files);event.currentTarget.value='';}}/>
      {queue.map(item=><div className="document-queue-row" key={item.key}>
        <b title={item.file.name}>{item.file.name}</b>
        <label><span>Category</span><select aria-label={`Category for ${item.file.name}`} value={item.category} onChange={event=>update(item.key,'category',event.target.value)}><option value="">Choose category</option>{categories.map(category=><option key={category.value} value={category.value}>{category.label}</option>)}</select></label>
        <label><span>Plot association</span><select aria-label={`Plot for ${item.file.name}`} value={item.plotId} onChange={event=>update(item.key,'plotId',event.target.value)}><option value="">Whole farm</option>{plots.map(plot=><option key={plot.id} value={plot.id}>{plot.name}</option>)}</select></label>
        <label><span>Source</span><input aria-label={`Source for ${item.file.name}`} value={item.source} onChange={event=>update(item.key,'source',event.target.value)} placeholder="Provider or person"/></label>
        <label><span>Observation start</span><input aria-label={`Start date for ${item.file.name}`} type="date" value={item.start} onChange={event=>update(item.key,'start',event.target.value)}/></label>
        <label><span>Observation end</span><input aria-label={`End date for ${item.file.name}`} type="date" value={item.end} onChange={event=>update(item.key,'end',event.target.value)}/></label>
        <button className="quiet" type="button" onClick={()=>setQueue(current=>current.filter(entry=>entry.key!==item.key))}>Remove</button>
      </div>)}
      {queue.length>0&&<button className="primary" disabled={busy}>{busy?'Saving files…':'Upload batch'}</button>}
    </form>
    {error&&<p role="alert" className="api-error">{error}</p>}{notice&&<p role="status" className="setup-notice">{notice}</p>}
    <ul className="document-records">{documents.map(item=><li key={String(item.id)}><b>{String(item.filename)}</b><span>{String(item.category)} · {item.plot_id?plots.find(plot=>plot.id===item.plot_id)?.name??'Plot association':'Whole farm'} · {String(item.byte_size)} bytes</span><small>{String(item.provenance)} · {String(item.processing_status)} · {String(item.validation_status)}{item.duplicate?' · duplicate':''}</small></li>)}</ul>
  </section>;
}

function message(value: unknown): string { return value instanceof Error ? value.message : 'The backend could not save these files.'; }
