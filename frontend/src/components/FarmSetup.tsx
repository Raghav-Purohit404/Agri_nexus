import { useEffect, useState } from 'react';
import { createFarm, createPlot, listFarms, listPlots, updatePlot } from '../api/client';
import { DocumentUploadPanel } from './DocumentUploadPanel';
import { BoundaryMap } from './BoundaryMap';

type Farm = Record<string, unknown>;
type Plot = Record<string, unknown>;
type SetupDraft = { farmName: string; country: string; region: string; longitude: string; latitude: string; farmId: string; plotName: string; geometryText: string; crop: string; soilTexture: string; waterSource: string };
const draftKey = 'farm-twin.setup-draft.v1';
function readDraft(): SetupDraft {
  try { const value = localStorage.getItem(draftKey); return value ? { ...emptyDraft, ...JSON.parse(value) } : emptyDraft; } catch { return emptyDraft; }
}
const emptyDraft: SetupDraft = { farmName: '', country: 'IN', region: 'IN-RJ', longitude: '', latitude: '', farmId: '', plotName: '', geometryText: '', crop: '', soilTexture: '', waterSource: '' };

export function FarmSetup({ token, onClose }: { token: string; onClose: () => void }) {
  const [farms, setFarms] = useState<Farm[]>([]);
  const [plots, setPlots] = useState<Plot[]>([]);
  const [draft, setDraft] = useState<SetupDraft>(readDraft);
  const [editingPlotId, setEditingPlotId] = useState('');
  const [boundaryPoints, setBoundaryPoints] = useState<[number, number][]>([]);
  const { farmId, farmName, country, region, longitude, latitude, plotName, geometryText, crop, soilTexture, waterSource } = draft;
  const setField = (field: keyof SetupDraft, value: string) => setDraft(current => ({ ...current, [field]: value }));
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);

  async function refreshFarms(preferredId?: string) {
    const result = await listFarms(token);
    setFarms(result);
    const nextId = preferredId ?? (farmId || String(result[0]?.id ?? ''));
    setField('farmId', nextId);
    const selected = result.find(item => item.id === nextId);
    if (Array.isArray(selected?.reference_point) && !longitude && !latitude) {
      setField('longitude', String(selected.reference_point[0])); setField('latitude', String(selected.reference_point[1]));
    }
    if (nextId) setPlots(await listPlots(token, nextId));
  }

  useEffect(() => { void refreshFarms().catch(reason => setError(message(reason))); }, []);
  useEffect(() => { try { localStorage.setItem(draftKey, JSON.stringify(draft)); } catch { /* private browsing may disable storage; form remains usable */ } }, [draft]);

  async function submitFarm(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setNotice(''); setBusy(true);
    try {
      const lon = Number(longitude), lat = Number(latitude);
      if (!Number.isFinite(lon) || lon < -180 || lon > 180 || !Number.isFinite(lat) || lat < -90 || lat > 90) throw new Error('Enter a valid longitude and latitude in WGS84 degrees.');
      const created = await createFarm(token, { name: farmName.trim(), country_iso: country.trim().toUpperCase(), region_code: region.trim() || undefined, reference_point: [lon, lat] });
      await refreshFarms(String(created.id)); setField('farmName', ''); setNotice('Farm saved to the backend. Location is user supplied; boundary is not surveyed.');
    } catch (reason) { setError(message(reason)); } finally { setBusy(false); }
  }

  async function submitPlot(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setNotice(''); setBusy(true);
    try {
      if (!farmId) throw new Error('Create or select a farm first.');
      let parsed: unknown;
      try { parsed = JSON.parse(geometryText); } catch { throw new Error('Enter valid GeoJSON for a Polygon.'); }
      const geometry = parsed && typeof parsed === 'object' && 'type' in parsed && parsed.type === 'Feature' && 'geometry' in parsed
        ? parsed.geometry : parsed;
      if (!geometry || typeof geometry !== 'object' || !('type' in geometry) || geometry.type !== 'Polygon' || !('coordinates' in geometry)) throw new Error('Plot boundary must be a GeoJSON Polygon.');
      const payload = { name: plotName.trim(), geometry, eligible_uses: ['CROPLAND', 'FALLOW'], metadata: {
        ...(crop.trim() ? { crop: { value: crop.trim(), provenance: 'IMPORTED', needs_verification: true } } : {}),
        ...(soilTexture.trim() ? { soil_texture: { value: soilTexture.trim(), provenance: 'IMPORTED', needs_verification: true } } : {}),
        ...(waterSource.trim() ? { water_source: { value: waterSource.trim(), provenance: 'IMPORTED', needs_verification: true } } : {}),
      } };
      if (editingPlotId) await updatePlot(token, editingPlotId, payload);
      else await createPlot(token, farmId, payload);
      setPlots(await listPlots(token, farmId)); setField('plotName', ''); setField('geometryText', ''); setEditingPlotId(''); setBoundaryPoints([]); setNotice('Plot saved. The backend validated the boundary and calculated its area.');
    } catch (reason) { setError(message(reason)); } finally { setBusy(false); }
  }

  return <section className="farm-setup panel-card" aria-labelledby="farm-setup-title">
    <div className="panel-title"><div><span className="eyebrow">FARM WORKSPACE</span><h2 id="farm-setup-title">Set up farms and plots</h2></div><button className="outline" onClick={onClose}>Return to planner</button></div>
    <p className="helper">Farm records and plot boundaries save to the connected backend. Enter only locations and boundaries you know; geometry is validated by the server.</p>
    {error && <p role="alert" className="api-error">{error}</p>}{notice && <p role="status" className="setup-notice">{notice}</p>}
    <div className="setup-columns">
      <form className="setup-form" onSubmit={submitFarm}>
        <h3>Create a farm</h3>
        <label className="field-label" htmlFor="farm-name">Farm name</label><input id="farm-name" value={farmName} onChange={event=>setField('farmName',event.target.value)} required maxLength={120}/>
        <div className="setup-row"><div><label className="field-label" htmlFor="farm-country">Country code</label><input id="farm-country" value={country} onChange={event=>setField('country',event.target.value)} required maxLength={2}/></div><div><label className="field-label" htmlFor="farm-region">State or region code</label><input id="farm-region" value={region} onChange={event=>setField('region',event.target.value)} maxLength={16}/></div></div>
        <div className="setup-row"><div><label className="field-label" htmlFor="farm-lon">Reference longitude</label><input id="farm-lon" inputMode="decimal" value={longitude} onChange={event=>setField('longitude',event.target.value)} required/></div><div><label className="field-label" htmlFor="farm-lat">Reference latitude</label><input id="farm-lat" inputMode="decimal" value={latitude} onChange={event=>setField('latitude',event.target.value)} required/></div></div>
        <button className="primary" disabled={busy}>Save farm</button>
      </form>
      <form className="setup-form" onSubmit={submitPlot}>
        <h3>{editingPlotId ? 'Edit plot' : 'Add a plot'}</h3>
        <label className="field-label" htmlFor="farm-choice">Farm</label><select id="farm-choice" value={farmId} onChange={event=>{const selected=farms.find(farm=>farm.id===event.target.value);setField('farmId',event.target.value);if(Array.isArray(selected?.reference_point)){setField('longitude',String(selected.reference_point[0]));setField('latitude',String(selected.reference_point[1]));}void listPlots(token,event.target.value).then(setPlots).catch(reason=>setError(message(reason)));}} required><option value="">Select a farm</option>{farms.map(farm=><option key={String(farm.id)} value={String(farm.id)}>{String(farm.name)}</option>)}</select>
        <label className="field-label" htmlFor="plot-name">Plot name or identifier</label><input id="plot-name" value={plotName} onChange={event=>setField('plotName',event.target.value)} required maxLength={120}/>
        <div className="setup-row"><div><label className="field-label" htmlFor="plot-crop">Current crop (optional)</label><input id="plot-crop" value={crop} onChange={event=>setField('crop',event.target.value)} placeholder="As reported by farmer"/></div><div><label className="field-label" htmlFor="plot-soil">Soil or texture (optional)</label><input id="plot-soil" value={soilTexture} onChange={event=>setField('soilTexture',event.target.value)} placeholder="Unverified until supported by report"/></div></div>
        <label className="field-label" htmlFor="plot-water">Water source (optional)</label><input id="plot-water" value={waterSource} onChange={event=>setField('waterSource',event.target.value)} placeholder="Well, canal, rainwater, other"/>
        {Number.isFinite(Number(longitude)) && Number.isFinite(Number(latitude)) && longitude && latitude && <BoundaryMap key={`${longitude},${latitude}`} center={[Number(longitude), Number(latitude)]} points={boundaryPoints} onChange={points=>{setBoundaryPoints(points);if(points.length>=3){const ring=[...points,points[0]];setField('geometryText',JSON.stringify({type:'Polygon',coordinates:[ring]}));}}}/>}
        <label className="field-label" htmlFor="plot-geojson">Boundary GeoJSON</label><textarea id="plot-geojson" value={geometryText} onChange={event=>setField('geometryText',event.target.value)} required rows={5} placeholder='{"type":"Polygon","coordinates":[...]}'/>
        <p className="helper">Paste a surveyed or user-drawn WGS84 polygon. The server rejects invalid boundaries; this form does not estimate coordinates or area.</p>
        {editingPlotId&&<button type="button" className="outline" onClick={()=>{setEditingPlotId('');setField('plotName','');setField('geometryText','');setBoundaryPoints([]);}}>Cancel edit</button>}<button className="primary" disabled={busy || !farmId}>{editingPlotId ? 'Save plot changes' : 'Save plot'}</button>
      </form>
    </div>
    <div className="farm-list"><h3>Saved plots</h3>{!plots.length?<p>No plots in this farm yet.</p>:<ul>{plots.map(plot=><li key={String(plot.id)}><b>{String(plot.name)}</b><span>{typeof plot.area_m2==='number'?`${plot.area_m2.toFixed(2)} m² · `:''}backend validated</span><button type="button" className="outline" onClick={()=>{const geometry=plot.geometry;const coordinates=(geometry as {coordinates?: number[][][]}|undefined)?.coordinates?.[0];setBoundaryPoints(coordinates?.slice(0,-1).map(([lon,lat])=>[lon!,lat!])??[]);setEditingPlotId(String(plot.id));setField('plotName',String(plot.name));setField('geometryText',JSON.stringify(geometry));const metadata=plot.metadata as Record<string,{value?:string}>|undefined;setField('crop',metadata?.crop?.value??'');setField('soilTexture',metadata?.soil_texture?.value??'');setField('waterSource',metadata?.water_source?.value??'');}}>Edit plot</button></li>)}</ul>}</div>
    {farmId&&<DocumentUploadPanel token={token} propertyId={farmId} plots={plots.map(plot=>({id:String(plot.id),name:String(plot.name)}))}/>}
  </section>;
}

function message(value: unknown): string { return value instanceof Error ? value.message : 'The backend could not save this record.'; }
