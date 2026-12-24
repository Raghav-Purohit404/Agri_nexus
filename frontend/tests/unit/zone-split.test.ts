import { afterEach, expect, it } from 'vitest';
import { usePlanner } from '../../src/state/store';
import { mpArea } from '../../src/geometry/geom';

afterEach(()=>usePlanner.getState().applyWorkspace([],{}));

it('splits a zone without changing its area and restores it on undo',()=>{
  const ring:[number,number][]=[[0,0],[10,0],[10,10],[0,10],[0,0]];
  usePlanner.getState().applyWorkspace(
    [{id:'p',name:'Plot',areaSqft:100,boundaryFt:ring,eligibleUses:[]}],
    {p:{plotId:'p',zones:[{id:'z',kind:'crop',irrigation:{kind:'none'},geometryFt:[[ring]]}]}}
  );
  usePlanner.getState().split('z',[[5,-1],[5,11]]);
  const zones=usePlanner.getState().layouts.p!.zones;
  expect(zones).toHaveLength(2);
  expect(zones.reduce((sum,z)=>sum+mpArea(z.geometryFt),0)).toBeCloseTo(100);
  usePlanner.getState().undo();
  expect(usePlanner.getState().layouts.p!.zones).toHaveLength(1);
});

it('does not split locked zones',()=>{
  const ring:[number,number][]=[[0,0],[10,0],[10,10],[0,10],[0,0]];
  usePlanner.getState().applyWorkspace(
    [{id:'p',name:'Plot',areaSqft:100,boundaryFt:ring,eligibleUses:[]}],
    {p:{plotId:'p',zones:[{id:'z',kind:'crop',locked:true,irrigation:{kind:'none'},geometryFt:[[ring]]}]}}
  );
  usePlanner.getState().split('z',[[5,-1],[5,11]]);
  expect(usePlanner.getState().layouts.p!.zones).toHaveLength(1);
});
