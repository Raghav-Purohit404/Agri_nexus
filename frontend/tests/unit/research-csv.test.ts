import { expect, it } from 'vitest';
import { csvDataset, parseCsv } from '../../src/researchCsv';

it('parses quoted CSV fields and preserves embedded newlines',()=>{
  expect(parseCsv('\uFEFFevent_id,variable,value\r\na,"rain, daily",12\r\nb,"two\nlines",\r\n'))
    .toEqual([['event_id','variable','value'],['a','rain, daily','12'],['b','two\nlines','']]);
});

it('maps numeric values and keeps missing values null',()=>{
  const rows=parseCsv('id,n\na,0\nb,');
  expect(csvDataset(rows,['event_id','value'],'Rain')).toEqual({
    name:'Rain',events:[{event_id:'a',value:0},{event_id:'b',value:null}]
  });
});

it('rejects malformed and duplicate mappings',()=>{
  expect(()=>parseCsv('a,a\n1,2')).toThrow();
  expect(()=>parseCsv('a\n"unfinished')).toThrow();
  expect(()=>csvDataset([['a','b'],['1','2']],['value','value'],'x')).toThrow();
  expect(()=>csvDataset([['a'],['bad']],['value'],'x')).toThrow();
});
