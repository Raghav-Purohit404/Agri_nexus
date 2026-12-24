import { useState } from 'react';
import { researchWorkspaceRequest, researchExecutionStatus } from '../api/client';
import { CsvReview, csvDataset, prepareCsv } from './CsvReview';
import type { Locale } from '../i18n';

export function ResearchWorkspace({token, locale}:{token:string; locale:Locale}) {
  const hi=locale==='hi';
  const [text,setText]=useState(''), [dataset,setDataset]=useState(''), [farm,setFarm]=useState('');
  const [scope,setScope]=useState(''), [cutoff,setCutoff]=useState(''), [seed,setSeed]=useState('42');
  const [message,setMessage]=useState(''), [busy,setBusy]=useState(false), [execution,setExecution]=useState('');
  const [error,setError]=useState('');
  const [csvRows,setCsvRows]=useState<string[][]>([]), [mapping,setMapping]=useState<string[]>([]);
  const [datasetName,setDatasetName]=useState('');
  async function lifecycle(action:'start'|'status'|'cancel'|'resume') {
    setBusy(true);setError('');
    try {
      const result=action==='status'?await researchExecutionStatus(token,execution):
        await researchWorkspaceRequest(token,action==='start'?'executions':
          'executions/'+encodeURIComponent(execution)+'/'+action,
          action==='start'?{dataset_id:dataset,seed:Number(seed),total:300}:{},crypto.randomUUID());
      if(result.execution_id)setExecution(String(result.execution_id));
      setMessage(JSON.stringify(result,null,2));
    } catch(e){setError(e instanceof Error?e.message:'Request failed');}
    finally{setBusy(false);}
  }
  async function submit(kind:'datasets'|'snapshots') {
    setBusy(true);setError('');setMessage('');
    try {
      const body=kind==='datasets'?(csvRows.length?csvDataset(csvRows,mapping,datasetName):JSON.parse(text) as unknown):
        {dataset_id:dataset,farm_id:farm,consent_scope:scope,as_of:cutoff,split_id:'manual',transform_hash:'identity-v1'};
      const result=await researchWorkspaceRequest(token,kind,body,crypto.randomUUID());
      setMessage(JSON.stringify(result,null,2));
      if(kind==='datasets')setDataset(String(result.dataset_id));
    } catch(e){setError(e instanceof Error?e.message:'Request failed');}
    finally{setBusy(false);}
  }
  let eventCount:number|null=null;
  try {
    const parsed=JSON.parse(text) as {events?:unknown};
    if(Array.isArray(parsed?.events))eventCount=parsed.events.length;
  } catch { /* The editor can contain an unfinished draft. */ }
  return <details className="research-data">
    <summary><span><span className="eyebrow">DATA MANAGEMENT</span><strong>{hi?'अनुसंधान डेटा':'Research data workspace'}</strong></span><span className="details-chevron">⌄</span></summary>
    <p>{hi?'केवल अनुमति प्राप्त रिकॉर्ड आयात करें।':'Import consented event revisions, create a time-bound snapshot, or inspect an execution.'}</p>
    <div className="data-workspace-grid">
      <section><h3>01 · Import dataset</h3><label className="file-picker">Choose JSON or CSV file
        <input type="file" accept=".json,.csv,application/json,text/csv" onChange={async e=>{
          const file=e.target.files?.[0];if(!file)return;
          if(file.size>5_000_000){setError('File exceeds 5 MB.');return;}
          try{
            const content=await file.text();
            if(file.name.toLowerCase().endsWith('.csv')){
              const parsed=prepareCsv(content);setCsvRows(parsed.rows);setMapping(parsed.mapping);
              setDatasetName(file.name.replace(/\.csv$/i,''));setText('');
            } else {setCsvRows([]);setText(content);}
            setError('');
          }catch(e){setError(e instanceof Error?e.message:'Could not read file.');}
        }}/></label>
        {csvRows.length>0&&<CsvReview rows={csvRows} mapping={mapping} setMapping={setMapping} name={datasetName} setName={setDatasetName}/>}
        {csvRows.length===0&&<label>Dataset JSON<textarea value={text} onChange={e=>setText(e.target.value)} rows={6} placeholder='{"name":"My dataset","events":[]}'/></label>}
        <small>{csvRows.length?'Review mappings above before importing.':eventCount===null?'Expected a named dataset with an events array.':eventCount+' events in draft'}</small>
        <button className="primary" disabled={busy||(!text.trim()&&!csvRows.length)} onClick={()=>void submit('datasets')}>Import dataset</button>
      </section>
      <section><h3>02 · Create snapshot</h3>
        {[[dataset,setDataset,'Dataset ID'],[farm,setFarm,'Farm ID'],[scope,setScope,'Consent scope'],
          [cutoff,setCutoff,'As of (ISO timestamp with offset)']].map(([value,set,label])=>
          <label key={String(label)}>{String(label)}<input value={String(value)} onChange={e=>(set as (v:string)=>void)(e.target.value)}/></label>)}
        <button className="outline" disabled={busy||!dataset||!farm||!scope||!cutoff} onClick={()=>void submit('snapshots')}>Create snapshot</button>
      </section>
      <section><h3>03 · Execution</h3><label>Seed<input type="number" value={seed} onChange={e=>setSeed(e.target.value)}/></label>
        <button className="primary" disabled={busy||!dataset||!seed||!Number.isInteger(Number(seed))} onClick={()=>void lifecycle('start')}>Start heat benchmark</button>
        <label>Execution ID<input value={execution} onChange={e=>setExecution(e.target.value)}/></label>
        <div className="output-actions">{(['status','cancel','resume'] as const).map(action=><button className="outline" key={action} disabled={busy||!execution}
          onClick={()=>void lifecycle(action)}>{action}</button>)}</div>
      </section>
    </div>
    {error&&<p role="alert" className="api-error">{error}</p>}
    {message&&<pre role="status">{message}</pre>}
  </details>;
}
