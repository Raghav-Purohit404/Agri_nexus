import type { OptimizationResult } from './types';
import { parseOptimizationResult, readApiJson } from './runtime';
const base=(import.meta.env.VITE_API_BASE as string|undefined)??'/api/v1';
export async function loadDemoOptimization():Promise<OptimizationResult>{const response=await fetch(`${base}/optimize`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({fixture:'plot-planner-demo',horizonYears:1})});if(!response.ok)throw new Error(`Planner API returned ${response.status}`);return parseOptimizationResult(await readApiJson(response));}
