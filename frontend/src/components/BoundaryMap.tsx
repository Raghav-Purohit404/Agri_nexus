import { MapContainer, Marker, Polygon, TileLayer, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

type LonLat = [number, number];
const markerIcon = new L.DivIcon({ className: 'boundary-vertex', html: '<span></span>', iconSize: [14, 14], iconAnchor: [7, 7] });

function ClickCapture({ add }: { add: (point: LonLat) => void }) {
  useMapEvents({ click(event) { add([event.latlng.lng, event.latlng.lat]); } });
  return null;
}

/** Map events provide geographic coordinates directly; no screen-pixel georeferencing is performed. */
export function BoundaryMap({ center, points, onChange }: { center: LonLat; points: LonLat[]; onChange: (points: LonLat[]) => void }) {
  const valid = points.length >= 3;
  return <div className="boundary-map-wrap">
    <div className="boundary-map-tools"><span>Basemap · EPSG:4326 input · server area EPSG:32643</span>
      <button type="button" className="outline" onClick={() => onChange(points.slice(0, -1))} disabled={!points.length}>Undo point</button>
      <button type="button" className="outline" onClick={() => onChange([])} disabled={!points.length}>Clear boundary</button>
    </div>
    <MapContainer center={[center[1], center[0]]} zoom={17} scrollWheelZoom className="boundary-map" aria-label="Geographic plot boundary map">
      <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      <ClickCapture add={point => onChange([...points, point])} />
      {points.map((point, index) => <Marker key={`${index}-${point.join(',')}`} position={[point[1], point[0]]} icon={markerIcon} />)}
      {valid && <Polygon positions={[...points.map(([lon, lat]) => [lat, lon] as [number, number]), [points[0]![1], points[0]![0]]]} pathOptions={{ color: '#477d53', fillOpacity: 0.24 }} />}
    </MapContainer>
    <p className="helper">Click the basemap to add surveyed boundary vertices. Coordinates come from map geography and are sent as WGS84 GeoJSON. At least three distinct points are needed.</p>
  </div>;
}
