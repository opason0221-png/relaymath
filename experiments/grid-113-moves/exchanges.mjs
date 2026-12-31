// Exact neighborhood of any valid 112-site grid using corner-incidence counts.
// Offline only. Run node exchanges.mjs FILE [k]. Input: Relay grid-113.json
// (binary rows) or a JSON file with a 'points' array (zero-based [x,y] pairs).
// Output uses ONE-based (row,column) pairs, matching the public experiment.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'

const data = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const limit = Number(process.argv[3] ?? 4)
assert(Number.isInteger(limit) && limit >= 0 && limit <= 5)
const n = 14, cells = Array.from({ length: n*n }, (_,i) => i)
const sites = data.points ?? data.reference.flatMap((r,y) =>
  [...r].flatMap((b,x) => b==='1' ? [[x,y]] : []))
assert(sites.length===112 && sites.every(p => p.length===2 &&
  p.every(x=>Number.isInteger(x) && x>=0 && x<n)))
const old = new Set(sites.map(([x,y])=>y*n+x))
assert.equal(old.size,112)
const marked = [...old].sort((a,b)=>a-b)
const gaps = cells.filter(i=>!old.has(i))
const on = Uint8Array.from(cells,i=>old.has(i)?1:0)
const touching = cells.map(()=>[])
const blocks = []
const sole = []
const missing = new Uint16Array(n*n)
let triples = 0
// Generate by choosing two rows, then the left column.
for (let y=0;y<n;y++) for (let z=y+1;z<n;z++) {
  const d=z-y
  for(let x=0;x+d<n;x++){
    const a=y*n+x, b=z*n+x
    const q=[a,a+d,b,b+d]
    blocks.push(q)
    const free=q.filter(i=>!on[i])
    assert(free.length>0)
    if(free.length!==1) continue
    const t=triples++
    sole[t]=free[0]
    missing[free[0]]++
    for(const v of q) if(on[v]) touching[v].push(t)
  }
}
assert.equal(blocks.length,819)
const cuts = new Uint8Array(triples)
const stats=Array.from({length:limit+1},(_,k)=>({k,deletedSets:0,available:{},groups:0,defects:{},valid:0}))
const coord=v=>[1+Math.floor(v/n),1+v%n]
const removed=[], added=[]
function proposals(st,options,base,count){
  if(count===0){
    st.groups++
    const bad=blocks.filter(q=>q.every(v=>on[v]===1))
    st.defects[bad.length]=(st.defects[bad.length]??0)+1
    if(!bad.length) st.valid++
    if(st.k<=3 || !bad.length) console.log(JSON.stringify({
        k:st.k,remove:removed.map(coord),add:added.map(coord),
        squares:bad.map(q=>q.map(coord))}))
    return
  }
  for(let j=base;j<=options.length-count;j++){
    const v=options[j]
    added.push(v); on[v]=1
    proposals(st,options,j+1,count-1)
    added.pop(); on[v]=0
  }
}
function walk(base,k,available){
  const st=stats[k]
  st.deletedSets++
  st.available[available]=(st.available[available]??0)+1
  if(available>k){
    const opts=gaps.filter(x=>missing[x]===0)
    assert.equal(opts.length,available)
    proposals(st,opts,0,k+1)
  }
  if(k===limit) return
  for(let j=base;j<marked.length;j++){
    const v=marked[j], hits=touching[v]
    let next=available
    on[v]=0;removed.push(v)
    // A triple stops blocking its new corner as soon as its first old corner leaves.
    for(let i=0;i<hits.length;i++){
      const t=hits[i]
      if(cuts[t]++===0 && --missing[sole[t]]===0) next++
    }
    walk(j+1,k+1,next)
    for(let i=0;i<hits.length;i++){
      const t=hits[i]
      if(--cuts[t]===0)missing[sole[t]]++
    }
    on[v]=1;removed.pop()
  }
}
walk(0,0,gaps.filter(x=>missing[x]===0).length)
let expected=1
for(const st of stats){
  if(st.k) expected = expected*(113-st.k)/st.k
  assert.equal(st.deletedSets,expected)
  console.log(JSON.stringify(st))
}
