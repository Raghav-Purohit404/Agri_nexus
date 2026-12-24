import { create } from 'zustand';
import { crops } from '../api/fixtures';
import type { Layout, PlotDTO, Zone, LandUse, IrrigationKind } from '../api/types';
import { moveRingVertex, paintRegion, pointInMP, splitByLine, mpArea, toMP, type PaintZone, type Point, type Ring } from '../geometry/geom';

type Tool = 'select'|'paint'|'erase'|'split';
interface PlannerState {
  plots: PlotDTO[]; layouts: Record<string,Layout>; selectedPlotId: string; selectedZoneId?: string;
  tool: Tool; cropId: string; landUse: LandUse; irrigation: IrrigationKind;
  history: Record<string,Layout[]>; future: Record<string,Layout[]>; tab: string;
  selectPlot: (id:string)=>void; setTool:(tool:Tool)=>void; setCrop:(id:string)=>void; setUse:(use:LandUse)=>void; setIrrigation:(kind:IrrigationKind)=>void;
  selectZone:(id?:string)=>void; paint:(ring:Ring)=>void; erase:(id:string)=>void; moveVertex:(zoneId:string,polygonIndex:number,vertexIndex:number,point:Point)=>boolean; toggleLock:(id:string)=>void; split:(id:string,ring:Ring)=>void;
  undo:()=>void; redo:()=>void; setTab:(tab:string)=>void; reset:()=>void;
  applyWorkspace:(plots:PlotDTO[],layouts:Record<string,Layout>)=>void;
}
const empty = (plots:PlotDTO[]):Record<string,Layout> => Object.fromEntries(plots.map((p)=>[p.id,{plotId:p.id,zones:[]} ]));
const paintable = (z:Zone):PaintZone => ({id:z.id,kind:z.kind,cropId:z.cropId,irrigation:z.irrigation,mp:z.geometryFt,locked:z.locked});
export const usePlanner = create<PlannerState>((set,get)=>({
  plots:[], layouts:{}, selectedPlotId:'', tool:'select', cropId:crops[0]!.id, landUse:'crop', irrigation:'drip', history:{}, future:{}, tab:'picture',
  selectPlot:(id)=>set({selectedPlotId:id,selectedZoneId:undefined}), setTool:(tool)=>set({tool}), setCrop:(cropId)=>set({cropId,landUse:'crop'}), setUse:(landUse)=>set({landUse}),setIrrigation:(irrigation)=>set({irrigation}),selectZone:(selectedZoneId)=>set({selectedZoneId}),setTab:(tab)=>set({tab}),
  paint:(ring)=>{const s=get(),p=s.plots.find(x=>x.id===s.selectedPlotId)!,layout=s.layouts[p.id]!,before=layout;
    const z:Zone={id:`zone-${Date.now()}`,kind:s.landUse,...(s.landUse==='crop'?{cropId:s.cropId}:{}),irrigation:{kind:s.irrigation},geometryFt:[]};
    const zones=paintRegion(toMP(p.boundaryFt),layout.zones.map(paintable),ring,{...paintable(z),mp:[]} as PaintZone) as unknown as Zone[];
    const clean=zones.map((zone)=>({...zone,geometryFt:(zone as unknown as PaintZone).mp}));
    set({layouts:{...s.layouts,[p.id]:{plotId:p.id,zones:clean}},history:{...s.history,[p.id]:[...(s.history[p.id]??[]),before].slice(-100)},future:{...s.future,[p.id]:[]}});
  },
  erase:(id)=>{const s=get(),p=s.selectedPlotId,layout=s.layouts[p]!;if(layout.zones.find(z=>z.id===id)?.locked)return;set({layouts:{...s.layouts,[p]:{...layout,zones:layout.zones.filter(z=>z.id!==id)}},history:{...s.history,[p]:[...(s.history[p]??[]),layout].slice(-100)},future:{...s.future,[p]:[]},selectedZoneId:undefined});},
  moveVertex:(zoneId,polygonIndex,vertexIndex,point)=>{const s=get(),p=s.selectedPlotId,plot=s.plots.find(item=>item.id===p)!,layout=s.layouts[p]!,zone=layout.zones.find(item=>item.id===zoneId);if(!zone||!pointInMP(point,toMP(plot.boundaryFt)))return false;const polygon=zone.geometryFt[polygonIndex];if(!polygon)return false;const ring=moveRingVertex(polygon[0]!,vertexIndex,point);if(!ring)return false;const geometryFt=zone.geometryFt.map((item,index)=>index===polygonIndex?[ring,...item.slice(1)]:item);set({layouts:{...s.layouts,[p]:{...layout,zones:layout.zones.map(item=>item.id===zoneId?{...item,geometryFt}:item)}},history:{...s.history,[p]:[...(s.history[p]??[]),layout].slice(-100)},future:{...s.future,[p]:[]},selectedZoneId:zoneId});return true;},
  toggleLock:(id)=>{const s=get(),p=s.selectedPlotId,l=s.layouts[p]!,old=l.zones.find(z=>z.id===id);if(!old)return;set({layouts:{...s.layouts,[p]:{...l,zones:l.zones.map(z=>z.id===id?{...z,locked:!z.locked}:z)}},history:{...s.history,[p]:[...(s.history[p]??[]),l].slice(-100)}});},
  split:(id,line)=>{
    const s=get(),p=s.selectedPlotId,l=s.layouts[p]!,zone=l.zones.find(z=>z.id===id);
    if(!zone||zone.locked||line.length<2)return;
    const [a,b]=splitByLine(zone.geometryFt,line[0]!,line[1]!);
    if(mpArea(a)<=0.01||mpArea(b)<=0.01)return;
    const second={...zone,id:zone.id+'-split-'+crypto.randomUUID(),geometryFt:b};
    set({layouts:{...s.layouts,[p]:{...l,zones:l.zones.flatMap(z=>z.id===id?[{...z,geometryFt:a},second]:[z])}},
      selectedZoneId:second.id,history:{...s.history,[p]:[...(s.history[p]??[]),l].slice(-100)},future:{...s.future,[p]:[]}});
  },
  undo:()=>{const s=get(),p=s.selectedPlotId,h=s.history[p]??[];if(!h.length)return;const prior=h[h.length-1]!;set({layouts:{...s.layouts,[p]:prior},history:{...s.history,[p]:h.slice(0,-1)},future:{...s.future,[p]:[...(s.future[p]??[]),s.layouts[p]! ]}});},
  redo:()=>{const s=get(),p=s.selectedPlotId,f=s.future[p]??[];if(!f.length)return;set({layouts:{...s.layouts,[p]:f[f.length-1]!},future:{...s.future,[p]:f.slice(0,-1)},history:{...s.history,[p]:[...(s.history[p]??[]),s.layouts[p]! ]}});},
  reset:()=>{const s=get();set({layouts:empty(s.plots),history:{},future:{},selectedZoneId:undefined});},
  applyWorkspace:(plots,layouts)=>set({plots,layouts,selectedPlotId:plots[0]?.id??'',selectedZoneId:undefined,history:{},future:{}}),
}));

