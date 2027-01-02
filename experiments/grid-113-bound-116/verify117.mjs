// Relay Math, January 2027. Independent row search for the 14 x 14 grid.
// The 13 x 13 bound is an input. No packages and no network.
import assert from 'node:assert/strict'
// BEGIN GRID
const N=14, maxMask=16383, countMasks=16384, S=13
const pop=new Uint8Array(countMasks), reverse=new Uint16Array(countMasks)
const atWeight=Array.from({length:15},()=>[])
for(let m=0;m<countMasks;m++){
  for(let i=0;i<N;i++) if(m&(1<<i)){
    pop[m]++;reverse[m]|=1<<(S-i)
  }
  atWeight[pop[m]].push(m)
}
// Enumerate hole positions directly. The ordered pair kept is the smallest
// top then bottom pair of HOLE masks among the four reflected copies.
function boundaries(target){
  const H=125-target, feasible=[]
  function put(i,m,r,cb){
    if(!r){cb(m);return}
    for(;i<=N-r;i++) put(i+1,m|(1<<i),r-1,cb)
  }
  for(let k=1;k<=H+1;k++){
    for(let a=0;a<=Math.min(k,H);a++){
      if(k-a>H)continue
      put(0,0,a,x=>{
        const X=reverse[x]
        if(x>X)return
        put(0,0,k-a,y=>{
          const Y=reverse[y]
          if(x>y || x>Y || (x===X && y>Y))return
          const corners=pop[x&8193]+pop[y&8193]
          if(corners===0)return
          const h=k-corners
          // Given the two horizontal rows, test the four inequalities
          // for the two vertical hole counts. Use a 4-bit corner code.
          let L=-1,R=-1
          const nw=x&1,sw=y&1,ne=x>>S,se=y>>S
          for(let n=0;n<=12;n++){
            if(n+a+sw<=H && n+k-a+nw<=H)L=n
            if(n+a+se<=H && n+k-a+ne<=H)R=n
          }
          if(L>=0 && R>=0 && L+R>=h)
            feasible.push((x<<N)+y)
        })
      })
    }
  }
  return feasible.sort((a,b)=>a-b)
}
function unpack(key,target){
  const x=key>>>N, y=key&maxMask, H=125-target
  const L=H-Math.max(pop[x]+(y&1),pop[y]+(x&1))
  const R=H-Math.max(pop[x]+(y>>S),pop[y]+(x>>S))
  return [maxMask-x,maxMask-y,L,R,pop[x&8190]+pop[y&8190]]
}
// The 14 choose k masks at each population k are aligned to 32-bit words.
// A set bit represents one mask that could still be used for the row.
const begin=[0]
for(const a of atWeight)begin.push(begin.at(-1)+Math.ceil(a.length/32))
const width=begin.at(-1), full=new Uint32Array(width), values=new Uint16Array(width*32)
const has=Array.from({length:N},()=>new Uint32Array(width))
for(const [k,arr]of atWeight.entries())for(let n=0;n<arr.length;n++) {
  const pos=32*begin[k]+n,m=arr[n]
  values[pos]=m;full[pos>>5]|=1<<pos
  for(let c=0;c<N;c++)if(m>>c&1)has[c][pos>>5]|=1<<pos
}
const sides=[full,has[0],has[S],Uint32Array.from(has[0],(a,i)=>a&has[S][i])]
// Precompute allowed rows at distance d by crossing out each forbidden column pair.
const allowed=Array.from({length:N},()=>[])
function prepare(){
  for(let gap=1;gap<=12;gap++){
    const known=[]
    for(let m=0;m<countMasks;m++){
      let pairs=m&(m>>gap)
      let ref=known[pairs]
      if(!ref){
        ref=known[pairs]=full.slice()
        for(let j=0;j<N-gap;j++)if(pairs&(1<<j)) {
          const a=has[j],b=has[j+gap]
          for(let w=0;w<width;w++)ref[w]&=~(a[w]&b[w])
        }
      }
      allowed[gap][m]=ref
    }
  }
}
function bits(v) {
  return pop[v&maxMask]+pop[(v>>>14)&maxMask]+pop[v>>>28]
}
// The domain kept in a search node is its entire current highest layer.
// All lighter choices can be reconstructed from the list of assigned rows.
const layer=()=>({k:0,n:0,words:0,ix:new Uint16Array(108),data:new Uint32Array(108)})
const scratch=Array.from({length:182},()=>Array.from({length:13},layer))
const filters=Array.from({length:13},()=>Array(14).fill(full))
const chosen=new Uint16Array(N)
let visits=0
function refill(f,side,out,from,to,depth) {
  for(let k=from;k>=to;k--){
    let n=0,columns=0
    for(let j=begin[k];j<begin[k+1];j++){
      let v=f[0][j]&f[1][j]&side[j]
      for(let u=2;v && u<depth;u++)v&=f[u][j]
      if(v){
        out.data[columns]=v
        out.ix[columns++]=j
        n+=bits(v)
      }
    }
    if(n){
      out.n=n;out.k=k;out.words=columns
      return k
    }
  }
  return -1
}
function intersect(prev,out,ok,side) {
  let n=0,columns=0
  for(let i=0;i<prev.words;i++){
    const w=prev.ix[i],v=prev.data[i]&ok[w]&side[w]
    if(v){
      out.data[columns]=v
      out.ix[columns++]=w
      n+=bits(v)
    }
  }
  out.n=n;out.k=prev.k;out.words=columns
  return n
}
// Track only upper bounds on the holes in the left and right sides.
// We intentionally drop the lower bound from the rotation for this check.
function walk(step,depth,free,want,L,R){
  visits++
  if(!free)return want<=0
  const a=scratch[step],b=scratch[step+1]
  let sum=0,card=20000,row=-1
  for(let m=free;m;m&=m-1){
    const i=31-Math.clz32(m&-m),d=a[i]
    sum+=d.k
    if(d.n<card||(d.n===card&&d.k>a[row].k)){card=d.n;row=i}
  }
  if(sum<want)return false
  const F=a[row], rest=free^(1<<row)
  for(let word=0;word<F.words;word++){
    let opts=F.data[word]
    candidates: while(opts){
      const x=values[(F.ix[word]<<5)+31-Math.clz32(opts)]
      opts^=1<<(31-Math.clz32(opts))
      const l=L-1+(x&1),r=R-1+(x>>13)
      if(l<0||r<0)continue
      chosen[row]=x
      const side=sides[(l===0?1:0)+(r===0?2:0)]
      let budget=sum-want
      for(let m=rest;m;m&=m-1){
        const i=31-Math.clz32(m&-m),gap=Math.abs(i-row)
        const f=filters[i], ok=f[depth]=allowed[gap][x]
        if(!intersect(a[i],b[i],ok,side)){
          if(!budget)continue candidates
          const top=a[i].k,k=refill(f,side,b[i],top-1,Math.max(0,top-budget),depth+1)
          if(k===-1)continue candidates
          budget-=top-k
        }
      }
      if(walk(step+1,depth+1,rest,want-F.k,l,r))return true
    }
  }
  // No assignment was made in this branch. Only one upper bound decreases.
  if(sum===want||F.k===0)return false
  const side=sides[(L===0?1:0)+(R===0?2:0)]
  const top=F.k
  if(refill(filters[row],side,b[row],top-1,Math.max(0,top-sum+want),depth)<0)return false
  for(let m=rest;m;m&=m-1){
    const i=31-Math.clz32(m&-m)
    intersect(a[i],b[i],full,full)
  }
  return walk(step+1,depth,free,want,L,R)
}
function test(t,b,L,R,target) {
  if((t&b&8193)===8193||L<0||R<0)return false
  chosen[0]=t;chosen[13]=b
  const side=sides[(L===0?1:0)+(R===0?2:0)]
  for(let i=1;i<=12;i++){
    const f=filters[i]
    f[0]=allowed[i][t];f[1]=allowed[13-i][b]
    if(refill(f,side,scratch[0][i],14,0,2)<0)return false
  }
  return walk(0,2,8190,target-pop[t]-pop[b],L,R)
}
function valid(witness,target) {
  let n=0
  for(let y=0;y<14;y++)for(let x=0;x<14;x++)if(witness[y]>>x&1){
    n++
    for(let s=1;y+s<14&&x+s<14;s++)
      if((witness[y]>>(x+s))&(witness[y+s]>>x)&(witness[y+s]>>(x+s))&1)return false
  }
  return n>=target
}
// END GRID
const [T='117',share='1/1']=process.argv.slice(2)
const target=Number(T),[part,total]=share.split('/').map(Number)
// Optional input audit. No interior search or controls in this mode.
if(share==='--boundaries'){
  assert(process.argv.length===4 && (target===117||target===118))
  const pairs=boundaries(target)
  assert.equal(pairs.length,target===117?488996:161864)
  const rows=pairs.map(v=>unpack(v,target).join(','))
  console.log(rows.join('\n'))
}else{
assert(process.argv.length<=4&&(target===117||target===118)&&/^[1-9]\d*\/[1-9]\d*$/.test(share)&&part<=total&&total<=65536)
const t0=Date.now()
prepare()
const cases=boundaries(target)
assert.equal(cases.length,target===117?488996:161864)
assert(test(8042,5566,7,7,112)&&valid(chosen,112))
assert(test(5566,14186,7,7,112)&&valid(chosen,112))
assert(!test(16383,16383,12,12,1)&&!test(0,0,12,12,169))
const counts=Array(8).fill(0)
const shares=Array.from({length:1024},()=>({n:0,counts:Array(8).fill(0),first:null,last:null,visits:0}))
let done=0,nextMark=30000,top=0,where=[],first=null,last
visits=0
console.log('Ready',cases.length,'boundary pairs, both controls OK, ms',Date.now()-t0)
for(let ix=part-1;ix<cases.length;ix+=total){
  const [t,b,L,R,h]=unpack(cases[ix],target)
  const v=visits
  if(test(t,b,L,R,target)){
    console.log('Survivor', t,b,Array.from(chosen),valid(chosen,target))
    throw Error('No bound certified.')
  }
  if((visits-v)>top){top=visits-v;where=[t,b]}
  if(!first)first=[t,b]
  last=[t,b]
  counts[h]++;done++
  const stats=shares[ix%1024]
  if(!stats.first)stats.first=[t,b]
  stats.last=[t,b]
  stats.counts[h]++;stats.n++;stats.visits+=visits-v
  if(Date.now()-t0>nextMark){
    console.log('progress',done,'cases,',visits,'states, ms',Date.now()-t0)
    nextMark=Date.now()-t0+60000
  }
}
assert.equal(done,Math.floor((cases.length-part)/total)+1)
console.log(JSON.stringify({target,share,done,counts,first,last,visits,top,where,ms:Date.now()-t0}))
if(total===1&&process.env.RELAY_SHOW_SHARDS==='1')console.log('SHARDS',JSON.stringify(shares))
console.log(total===1?'All excluded, conditional on a(13) <= 98.':'Partial check only.')
}

