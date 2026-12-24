import type { Layout, PlotDTO } from '../api/types';

export function PropertyOverview({plots, layouts, selected, onSelect}:{plots:PlotDTO[]; layouts:Record<string,Layout>; selected:string; onSelect:(id:string)=>void}) {
  return <section className="property-overview" aria-label="Property plot overview">
    <div className="overview-heading"><div><span className="eyebrow">PROPERTY AT A GLANCE</span>
      <h2>Explore your plots</h2><p>Select a plot to switch the design canvas.</p></div>
      <span className="overview-count">{plots.length} plots</span></div>
    <div className="overview-plots">{plots.map((plot,index)=>{
      const zones=layouts[plot.id]?.zones??[];
      const xs=plot.boundaryFt.map(p=>p[0]), ys=plot.boundaryFt.map(p=>p[1]);
      const minX=Math.min(...xs), maxX=Math.max(...xs), minY=Math.min(...ys), maxY=Math.max(...ys);
      const scale=80/Math.max(maxX-minX,maxY-minY,1);
      const points=(ring:number[][])=>ring.map(([x,y])=>`${60+(x!-((minX+maxX)/2))*scale},${48-(y!-((minY+maxY)/2))*scale}`).join(' ');
      return <button key={plot.id} className={'overview-plot '+(selected===plot.id?'selected':'')} aria-pressed={selected===plot.id} onClick={()=>onSelect(plot.id)}>
        <div className="overview-map"><svg viewBox="0 0 120 96" aria-hidden="true">
          <defs><pattern id={'grid-'+index} width="8" height="8" patternUnits="userSpaceOnUse"><path d="M8 0H0V8" fill="none" stroke="#cbded0" strokeWidth=".6"/></pattern></defs>
          <rect width="120" height="96" fill={'url(#grid-'+index+')'}/>
          <polygon points={points(plot.boundaryFt)} fill="#cfdfbd" stroke="#537d59" strokeWidth="1.8"/>
          {zones.flatMap(z=>z.geometryFt.map((poly,i)=><polygon key={z.id+'-'+i} points={points(poly[0]??[])} fill={z.kind==='water'?'#80b6cf':z.kind==='reclaim'?'#c5a77e':'#8cb57b'} stroke="#f6faf0" strokeWidth="1"/>))}
        </svg></div><div className="overview-info"><strong>{plot.name}</strong><span>{plot.areaSqft.toLocaleString()} sq ft</span>
          <small>{zones.length} zones</small></div>
      </button>;
    })}</div>
  </section>;
}
