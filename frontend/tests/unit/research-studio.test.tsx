import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { ResearchPanel } from '../../src/components/ResearchPanel';
import { PropertyOverview } from '../../src/components/PropertyOverview';

const api=vi.hoisted(()=>({submitResearch:vi.fn(),researchStatus:vi.fn()}));
vi.mock('../../src/api/client',()=>api);
afterEach(()=>{cleanup();vi.clearAllMocks();});

it('runs the selected study and renders returned measurements',async()=>{
  api.submitResearch.mockResolvedValue({job_id:'job-1'});
  api.researchStatus.mockResolvedValue({status:'SUCCEEDED',result:{kg:120,advance_paise:60000}});
  render(<ResearchPanel token="token" locale="en"/>);
  fireEvent.click(screen.getByRole('button',{name:/FPO advance allocation/}));
  fireEvent.change(screen.getByLabelText('Run profile'),{target:{value:'development'}});
  fireEvent.click(screen.getByRole('button',{name:/Run study/}));
  await waitFor(()=>expect(api.submitResearch).toHaveBeenCalledWith('token','FT03',20261214,expect.any(String),'development'));
  expect(await screen.findByText('Allocated kg')).toBeInTheDocument();
  expect(screen.getByText('120')).toBeInTheDocument();
});

it('selects plots from the property overview',()=>{
  const select=vi.fn();
  const plots=[{id:'a',name:'North',boundaryFt:[[0,0],[10,0],[10,10],[0,10]] as [number,number][],areaSqft:100,eligibleUses:[]},
    {id:'b',name:'South',boundaryFt:[[0,0],[5,0],[5,5]] as [number,number][],areaSqft:12.5,eligibleUses:[]}];
  render(<PropertyOverview plots={plots} layouts={{a:{plotId:'a',zones:[]},b:{plotId:'b',zones:[]}}} selected="a" onSelect={select}/>);
  expect(screen.getByRole('button',{name:/North/})).toHaveAttribute('aria-pressed','true');
  fireEvent.click(screen.getByRole('button',{name:/South/}));
  expect(select).toHaveBeenCalledWith('b');
});
