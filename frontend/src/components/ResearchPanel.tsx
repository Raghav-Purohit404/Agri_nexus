import { useEffect, useState } from 'react';
import { researchStatus, submitResearch } from '../api/client';
import type { Locale } from '../i18n';

const studies = [
  {id:'FT01', name:'Flowering heat warnings', hi:'फूल आने पर गर्मी की चेतावनी', focus:'Decision timing', color:'amber', icon:'sun'},
  {id:'FT02', name:'Interrupted irrigation', hi:'बिजली बाधा में सिंचाई', focus:'Water scheduling', color:'blue', icon:'water'},
  {id:'FT03', name:'FPO advance allocation', hi:'FPO अग्रिम आवंटन', focus:'Financial allocation', color:'green', icon:'finance'},
  {id:'FT04', name:'Policy stress search', hi:'नीति तनाव परीक्षण', focus:'Scenario search', color:'violet', icon:'network'},
] as const;

function StudyIcon({kind}:{kind:typeof studies[number]['icon']}) {
  return <svg viewBox="0 0 40 40" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    {kind==='sun'&&<><circle cx="20" cy="20" r="7"/><path d="M20 3v5m0 24v5M3 20h5m24 0h5M8 8l4 4m16 16 4 4M8 32l4-4m16-16 4-4"/></>}
    {kind==='water'&&<><path d="M20 4C16 12 8 19 8 26a12 12 0 0 0 24 0c0-7-8-14-12-22Z"/><path d="M13 26c0 4 3 7 7 8"/></>}
    {kind==='finance'&&<><rect x="5" y="11" width="30" height="23" rx="4"/><path d="M5 17h30M12 7h16m-12 16h9m-9 5h6"/></>}
    {kind==='network'&&<><path d="m9 9 22 5-13 17L9 9m9 22 15 2-2-19"/>{[[9,9],[31,14],[18,31],[33,33]].map(([x,y])=><circle key={x+','+y} cx={x} cy={y} r="3" fill="var(--icon-bg, white)"/>)}</>}
  </svg>;
}

type Bar = {label:string; value:number};
function resultBars(study:string, result:Record<string,unknown>):{title:string; bars:Bar[]}|null {
  if(study==='FT01'&&Array.isArray(result.frontier)) {
    const bars=result.frontier.flatMap((row:unknown)=>{
      if(!row||typeof row!=='object')return [];
      const r=row as Record<string,unknown>;
      const losses=r.losses as Record<string,unknown>|undefined;
      const v=losses?.ASK_FARMER;
      return typeof v==='number'&&Number.isFinite(v)&&typeof r.timely==='number'
        ?[{label:Math.round(r.timely*100)+'% timely',value:v}]:[];
    });
    return bars.length?{title:'Expected query loss',bars}:null;
  }
  if(study==='FT02'&&Array.isArray(result.sensitivity)) {
    const bars=result.sensitivity.flatMap((row:unknown)=>{
      if(!row||typeof row!=='object')return [];
      const r=row as Record<string,unknown>;
      return typeof r.mean_gain==='number'&&typeof r.actual_cut_probability==='number'
        ?[{label:Math.round(r.actual_cut_probability*100)+'% cuts',value:r.mean_gain}]:[];
    });
    return bars.length?{title:'Mean scheduling gain',bars}:null;
  }
  if(study==='FT03'&&typeof result.kg==='number'&&typeof result.advance_paise==='number')
    return {title:'Allocation summary',bars:[{label:'Allocated kg',value:result.kg}]};
  if(study==='FT04'&&Array.isArray(result.random_without_replacement)) {
    const bars=result.random_without_replacement.flatMap((row:unknown)=>{
      if(!row||typeof row!=='object')return [];
      const r=row as Record<string,unknown>;
      return typeof r.eligible==='number'&&typeof r.threshold==='number'
        ?[{label:'Threshold '+r.threshold,value:r.eligible}]:[];
    });
    return bars.length?{title:'Cases with eligible failures',bars}:null;
  }
  return null;
}

function ResultChart({chart}:{chart:{title:string;bars:Bar[]}}) {
  const max=Math.max(...chart.bars.map(b=>Math.abs(b.value)),0.000001);
  return <div className="result-chart"><h4>{chart.title}</h4>
    {chart.bars.map((b,i)=><div className="chart-row" key={i}><span>{b.label}</span>
      <div className="chart-track"><i className={b.value<0?'negative':''} style={{width:Math.abs(b.value)/max*100+'%',animationDelay:i*45+'ms'}}/></div>
      <b>{Number(b.value.toFixed(3))}</b></div>)}
  </div>;
}

export function ResearchPanel({token, locale}:{token:string; locale:Locale}) {
  const hi=locale==='hi';
  const [study,setStudy]=useState<string>('FT01');
  const [job,setJob]=useState('');
  const [runStudy,setRunStudy]=useState('FT01');
  const [seed,setSeed]=useState('20261214');
  const [mode,setMode]=useState<'smoke'|'development'|'benchmark'>('smoke');
  const [status,setStatus]=useState<Record<string,unknown>|null>(null);
  const [error,setError]=useState('');
  const [busy,setBusy]=useState(false);
  const [raw,setRaw]=useState(false);
  const [history,setHistory]=useState<{id:string;study:string;mode:string;seed:number}[]>([]);
  const active=!!job&&(!status||['QUEUED','RUNNING','PENDING'].includes(String(status.status)));
  useEffect(()=>{
    if(!job)return;
    let live=true; let timer:number|undefined;
    const poll=async()=>{try {
      const result=await researchStatus(token,job);
      if(!live)return;
      setStatus(result);
      if(['QUEUED','RUNNING','PENDING'].includes(String(result.status)))timer=window.setTimeout(()=>void poll(),1500);
    } catch(e){if(live){setError(e instanceof Error?e.message:'Status unavailable');setStatus({status:'UNAVAILABLE'});}}};
    void poll();return()=>{live=false;window.clearTimeout(timer);};
  },[job,token]);
  async function run() {
    setBusy(true);setError('');setStatus(null);setJob('');setRaw(false);
    try {
      const result=await submitResearch(token,study,Number(seed),crypto.randomUUID(),mode);
      const id=String(result.job_id);
      setRunStudy(study);setJob(id);
      setHistory(old=>[{id,study,mode,seed:Number(seed)},...old.filter(r=>r.id!==id)].slice(0,8));
    } catch(e){setError(e instanceof Error?e.message:'Run unavailable');}
    finally {setBusy(false);}
  }
  const result=status?.result&&typeof status.result==='object'?status.result as Record<string,unknown>:null;
  const chart=result?resultBars(runStudy,result):null;
  function download() {
    const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
    const link=document.createElement('a');link.href=url;link.download=runStudy+'-research.json';link.click();URL.revokeObjectURL(url);
  }
  return <section className="research-console" id="research">
    <div className="console-heading"><div><span className="eyebrow">FIELDNOTE LABS</span>
      <h2>{hi?'अनुसंधान कार्यक्षेत्र':'Research studio'}</h2>
      <p>{hi?'चार अध्ययनों के कृत्रिम परीक्षण चलाएं।':'Explore four scientific studies with reproducible synthetic runs.'}</p></div>
      <span className="lab-badge"><i/> RESEARCH ONLY</span></div>
    <div className="study-grid" aria-label="Select a research study">
      {studies.map(s=><button key={s.id} className={'study-card '+s.color+(study===s.id?' chosen':'')}
        aria-pressed={study===s.id} onClick={()=>setStudy(s.id)}>
        <span className="study-icon"><StudyIcon kind={s.icon}/></span>
        <span className="study-id">{s.id}</span><strong>{hi?s.hi:s.name}</strong><small>{s.focus}</small>
      </button>)}
    </div>
    <div className="console-controls">
      <label>{hi?'प्रोफ़ाइल':'Run profile'}<select value={mode} onChange={e=>setMode(e.target.value as typeof mode)}>
        <option value="smoke">Smoke · quick check</option><option value="development">Development</option>
        <option value="benchmark">Benchmark</option></select></label>
      <label>Random seed<input type="number" min="0" max="2147483547" value={seed} onChange={e=>setSeed(e.target.value)}/></label>
      <button className="primary run-button" disabled={busy||active||!seed||!Number.isInteger(Number(seed))||Number(seed)<0||Number(seed)>2147483547}
        onClick={()=>void run()}>{hi?'परीक्षण चलाएं':'▶ Run study'}</button>
    </div>
    {error&&<p className="api-error" role="alert">{error}</p>}
    {(busy||job)&&<div className="run-output" aria-live="polite">
      <div className="run-output-head"><strong>{runStudy} · Run results</strong>
        <span className={'run-state '+(active||busy?'working':'')}>{busy?'SUBMITTING':String(status?.status??'QUEUED')}</span></div>
      {(active||busy)&&<div className="loading-track"><i/></div>}
      {status?.error!=null&&<p role="alert">{String(status.error)}</p>}
      {chart&&<ResultChart chart={chart}/>}
      {result&&<><div className="output-actions"><button className="outline" onClick={()=>setRaw(!raw)} aria-expanded={raw}>{raw?'Hide':'Inspect'} raw result</button>
        <button className="outline" onClick={download}>↓ Export JSON</button></div>
        {raw&&<pre>{JSON.stringify(result,null,2)}</pre>}</>}
    </div>}
    {history.length>0&&<div className="run-history"><h4>Session runs</h4>
      {history.map(r=><button key={r.id} className={job===r.id?'current':''}
        onClick={()=>{setStatus(null);setError('');setRaw(false);setRunStudy(r.study);setJob(r.id);}}>
        <b>{r.study}</b><span>{r.mode} · seed {r.seed}</span><small>View →</small>
      </button>)}</div>}
    <p className="lab-note">Synthetic evidence · Experimental outputs do not establish field performance.</p>
  </section>;
}

