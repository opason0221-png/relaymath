// Node.js 18 or later. Run node verify_423.mjs [cases_423.csv].
// Reads only the supplied CSV. Checks all listed witnesses by a fresh row enumeration.
// The Python script independently derives the list of boundary pairs.
import fs from 'node:fs'
import assert from 'node:assert/strict'

const lines=fs.readFileSync(process.argv[2] || 'cases_423.csv','utf8').trim().split(/\r?\n/)
assert.equal(lines.shift(),'top,bottom,certificate,groups,maxima_2_to_13,forced_masks_2_to_13')
assert.equal(lines.length,423)
const keySet = new Set()
const pop=Array.from({length:16384},(_,k)=>k.toString(2).split('1').length-1)
const ints=s=>s.trim().split(/ +/).map(Number)
function fit(x,y,d){
  const z=x&y
  return (z&(z<<d))===0
}
function anyLayout(row,ids,slack,placed=[]){
  if(!ids.length)return placed
  const [i,...rest]=ids
  for(let cost=0;cost<=slack;cost++){
    for(const v of row[i].options[cost]){
      if(placed.every(([j,u])=>fit(u,v,Math.abs(i-j)))){
        const w=anyLayout(row,rest,slack-cost,[...placed,[i,v]])
        if(w)return w
      }
    }
  }
  return null
}
function* subsets(ids,n){
  if(!n){yield [];return}
  for(let i=0;i+n<=ids.length;i++)for(const tail of subsets(ids.slice(i+1),n-1))yield [ids[i],...tail]
}
function forcedSquares(row){
  const hits=[]
  for(let r=2;r<=13;r++)for(let s=r+1;s<=13;s++){
    for(let c=1;c+s-r<=14;c++){
      const q=(1<<(c-1))|(1<<(c+s-r-1))
      if((row[r].force&row[s].force&q)===q)hits.push([r,s,c,c+s-r])
    }
  }
  return hits
}
const inner=Array.from({length:12},(_,j)=>j+2)
const stats={}
let special=0
for(const line of lines){
  const [sa,sb,tag,cert,sc,sf]=line.split(',')
  const a=Number(sa), b=Number(sb), given=cert.split(' / ').map(ints)
  assert(Number.isInteger(a)&&a>=0&&a<16384&&Number.isInteger(b)&&b>=0&&b<16384)
  assert(fit(a,b,13))
  keySet.add(a*16384+b)
  const rows=[]
  let total=pop[a]+pop[b]
  for(const i of inner){
    const allowed=[]
    let cap=0,force=16383
    for(let k=0;k<=16383;k++){
      if(!fit(k,a,i-1)||!fit(k,b,14-i))continue
      allowed.push(k)
      if(pop[k]>cap){cap=pop[k];force=k}
      else if(pop[k]===cap)force&=k
    }
    total+=cap
    rows[i]={cap,force,options:[0,1,2].map(z=>allowed.filter(x=>pop[x]===cap-z))}
  }
  assert.equal(total,119)
  assert.deepEqual(inner.map(i=>rows[i].cap),ints(sc))
  assert.deepEqual(inner.map(i=>rows[i].force),ints(sf))
  const hits=forcedSquares(rows)
  const edges=hits.map(([x,y])=>(1<<x)|(1<<y))
  const disjoint=edges.some(e=>edges.some(f=>(e&f)===0))
  const shared=edges.reduce((m,e)=>m&e,16380)
  if(disjoint||!shared){
    assert.equal(tag,disjoint?'two squares':'triangle')
    for(const w of given)assert(hits.some(e=>e.every((z,k)=>z===w[k])))
    const selected=given.map(([x,y])=>(1<<x)|(1<<y))
    assert.equal(selected.reduce((x,y)=>x&y,16380),0)
    assert(pop[selected.reduce((x,y)=>x|y,0)]<=4)
  }else{
    const ids=given.flat()
    assert(ids.every(i=>inner.includes(i)))
    assert(ids.length<=4 && (new Set(ids)).size===ids.length)
    assert.equal(tag,given.length===2?'two pairs':ids.length===3?'three rows':'four rows')
    for(const g of given)assert.equal(anyLayout(rows,g,2-given.length),null)
    assert.equal(anyLayout(rows,ids,1),null)
  }
  if(a===16351 && b===7612){
    special++
    const four=[2,3,5,7]
    assert.equal(anyLayout(rows,four,1),null)
    let ok30=0
    for(const w of [[5493,6547,4835,15879]]){
      assert.equal(w.reduce((k,v)=>k+pop[v],0),30)
      assert(w.every((v,i)=>fit(a,v,four[i]-1)&&fit(b,v,14-four[i])))
      assert(w.every((v,i)=>w.slice(0,i).every((u,j)=>fit(u,v,four[i]-four[j]))))
      ok30++
    }
    let triples=0,quads=0
    for(const group of subsets(inner,3)){
      assert(anyLayout(rows,group,1))
      triples++
    }
    for(const group of subsets(four,3))assert.equal(anyLayout(rows,group,0),null)
    for(const group of subsets(inner,4))if(!anyLayout(rows,group,1))quads++
    assert.equal(triples,220)
    assert.equal(quads,6)
    console.log('Boundary',a,b,'all',triples,'triples allow a loss of at most one.')
    console.log('Four-row choices proving a two-point loss:',quads,'out of 495.')
    console.log('Rows 2,3,5,7: exact maximum 30. Checked witness:',Boolean(ok30))
  }
  stats[tag]=(stats[tag]||0)+1
}
assert.equal(keySet.size,423)
assert.equal(special,1)
assert.deepEqual(stats,{'two squares':411,triangle:3,'two pairs':6,'three rows':2,'four rows':1})
console.log('Listed cases verified:',keySet.size,JSON.stringify(stats))

