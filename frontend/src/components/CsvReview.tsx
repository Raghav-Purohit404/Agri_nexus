import { csvDataset, parseCsv } from '../researchCsv';
import { eventFields } from '../researchCsv';

export function CsvReview({rows,mapping,setMapping,name,setName}:{rows:string[][];mapping:string[];
  setMapping:(m:string[])=>void;name:string;setName:(n:string)=>void}) {
  return <div className="csv-review">
    <label>Dataset name<input value={name} onChange={e=>setName(e.target.value)}/></label>
    <p>{rows.length-1} records · Review column mapping before import.</p>
    <div className="mapping-list">{rows[0]!.map((header,i)=><label key={header}>
      <span>{header}<small>{rows[1]?.[i]||'Empty'}</small></span>
      <select value={mapping[i]??''} onChange={e=>setMapping(mapping.map((v,j)=>j===i?e.target.value:v))}>
        <option value="">Ignore column</option>{eventFields.map(f=><option key={f} value={f}>{f}</option>)}
      </select>
    </label>)}</div>
  </div>;
}

export function prepareCsv(text:string) {
  const rows=parseCsv(text);
  const mapping=rows[0]!.map(h=>eventFields.find(f=>f===h.trim())??'');
  return {rows,mapping};
}

export { csvDataset };
