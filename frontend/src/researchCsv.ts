export function parseCsv(text:string):string[][] {
  const rows:string[][]=[];let row:string[]=[],field='',quoted=false,closed=false;
  const input=text.replace(/^\uFEFF/,'');
  const finishField=()=>{row.push(field);field='';closed=false;};
  const finishRow=()=>{finishField();if(row.some(v=>v!==''))rows.push(row);row=[];};
  for(let i=0;i<input.length;i++){
    const c=input[i]!;
    if(quoted){
      if(c==='"'){if(input[i+1]==='"'){field+='"';i++;}else{quoted=false;closed=true;}}
      else field+=c;
    } else if(c==='"'&&!field&&!closed)quoted=true;
    else if(c===',')finishField();
    else if(c==='\n'||c==='\r'){if(c==='\r'&&input[i+1]==='\n')i++;finishRow();}
    else {if(closed||c==='"')throw new Error('Invalid CSV quoting.');field+=c;}
  }
  if(quoted)throw new Error('Unclosed CSV quote.');
  if(field||row.length||closed)finishRow();
  if(rows.length<2)throw new Error('CSV requires a header and at least one record.');
  const header=rows[0]!;
  if(header.some(v=>!v.trim())||new Set(header).size!==header.length)throw new Error('CSV headers must be unique and nonempty.');
  if(rows.length>1001||rows.some(r=>r.length!==header.length))throw new Error('CSV requires matching columns and at most 1000 records.');
  return rows;
}

export const eventFields=['event_id','revision_id','farm_id','plot_id','crop_cycle_id','source_id','variable',
  'value','unit','measurement_uncertainty','observation_time','valid_from','valid_to','forecast_issue_time',
  'first_available_time','ingestion_time','revision_time','model_version','ensemble_member','data_quality',
  'missingness_reason','evidence_class','provenance','consent_scope'] as const;

export function csvDataset(rows:string[][],mapping:string[],name:string) {
  const chosen=mapping.filter(Boolean);
  if(new Set(chosen).size!==chosen.length)throw new Error('Each destination field may be mapped once.');
  if(!name.trim())throw new Error('Dataset name is required.');
  const events=rows.slice(1).map(row=>{
    const event:Record<string,string|number|null>={};
    mapping.forEach((key,i)=>{
      if(!key)return;
      const raw=row[i]?.trim()??'';
      if(['revision_id','value','measurement_uncertainty'].includes(key)&&raw){
        const value=Number(raw);
        if(!Number.isFinite(value))throw new Error('Invalid number in '+key);
        event[key]=value;
      } else event[key]=raw||null;
    });
    if(!('value' in event))event.value=null;
    return event;
  });
  return {name:name.trim(),events};
}
