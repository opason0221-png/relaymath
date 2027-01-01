// Relay Math, December 2026 / January 2027. A second check using ranked lists.
// Run node corners.mjs 118 or node corners.mjs 118 --part 1/512. No packages or network.
// This tests a necessary condition using a(13) <= 98 as an input, not as a conclusion.
import assert from 'node:assert/strict'
// BEGIN CONSTANTS
const N = 14, M = 1 << N, LAST = N-1, full = M-1, corners = 1 + (1<<LAST)
// END CONSTANTS
const TARGET = Number(process.argv[2] || 118)
assert(Number.isInteger(TARGET) && TARGET >= 118 && TARGET <= 121)
// BEGIN KERNEL
const H = 125 - TARGET
const byWeight = Array.from({length:N+1},()=>[])
const wt = new Uint8Array(M), rev = new Uint16Array(M)
for(let a=0; a<M; ++a) {
  for (let j=0; j<N; ++j) if (a & (1<<j)) { wt[a]++; rev[a] += (1 << (LAST-j)) }
  byWeight[wt[a]].push(a)
}
// Pack all rows of a given weight into consecutive words. End padding stays zero.
const packs = byWeight.map(x=>Math.ceil(x.length/32))
const base = packs.map((_,k)=>packs.slice(0,k).reduce((s,x)=>s+x,0))
const words = base[N]+packs[N]
const all = new Uint32Array(words)
const pairFilter = Array.from({length:N},(_,d)=>Array.from({length:N-d},()=>new Uint32Array(words)))
for (let k=0;k<=N;k++) for(const [ix,mask] of byWeight[k].entries()) {
  const w=base[k]+(ix>>>5), bit=1<<(ix%32)
  all[w]|=bit
  // Two marked positions explicitly indexed by their column difference.
  const pts=[]
  for(let j=0;j<N;j++) if(mask&(1<<j)) {
    for(const i of pts) pairFilter[j-i][i][w]|=bit
    pts.push(j)
  }
}
const cache=Array.from({length:N},()=>new Map())
function keep(mask,d) {
  let signature=mask&(mask>>>d)
  const store=cache[d]
  if(store.has(signature))return store.get(signature)
  const b=all.slice()
  for(let j=0;j<N-d;j++) if(signature & (1<<j)){
    const invalid=pairFilter[d][j]
    for(let w=0;w<words;w++) b[w]&=~invalid[w]
  }
  store.set(signature,b)
  return b
}
function count(x) {
  x-=(x>>>1)&0x55555555
  x=(x&0x33333333)+((x>>>2)&0x33333333)
  return (((x+(x>>>4))&0x0f0f0f0f)*0x01010101)>>>24
}
// Interior rows in arbitrary order, intersecting the restrictions from assigned rows.
// Losing one or more points at a row leaves all other rows uncommitted.
const dims=Array.from({length:N},()=>Array(LAST).fill(null))
const rowUsed=new Uint8Array(N)
const weights=new Uint8Array(N)
const selected=new Uint16Array(N)
let visited=0
function place(r,x,depth) {
  selected[r]=x
  rowUsed[r]=1
  for(let i=1;i<LAST;i++) if(!rowUsed[i]) dims[i][depth]=keep(x,Math.abs(i-r))
}
function search(depth,need) {
  ++visited
  if(depth===N)return need<=0
  let sum=0, pick=0, smallest=M+1, high=0
  // For each remaining row, intersect the allowed masks from all placed rows.
  for(let i=1;i<LAST;i++) if(!rowUsed[i]){
    const filters=dims[i]
    let k=weights[i], num=0
    for(;k>=0;k--){
      const lim=base[k]+packs[k]
      for(let w=base[k];w<lim;w++){
        let u=filters[0][w]&filters[1][w]
        for(let d=2;u && d<depth;d++) u&=filters[d][w]
        if(u){num+=count(u);if(num>=smallest)break}
      }
      if(num)break
    }
    if(k<0)return false
    sum+=k
    if(num<smallest){smallest=num;pick=i;high=k}
  }
  if(sum<need)return false
  const f=dims[pick]
  for(let ix=0;ix<packs[high];ix++){
    const w=base[high]+ix
    let y=f[0][w]&f[1][w]
    for(let j=2;y && j<depth;j++) y&=f[j][w]
    while(y){
      const bit=31-Math.clz32(y & -y)
      y &= y-1
      const x=byWeight[high][ix*32+bit]
      place(pick,x,depth)
      if(search(depth+1,need-high))return true
      rowUsed[pick]=0
    }
  }
  if(sum===need || high===0)return false
  const was=weights[pick]
  weights[pick]=high-1
  const found=search(depth,need)
  weights[pick]=was
  return found
}
function possible(top,bottom,T) {
  rowUsed.fill(0);weights.fill(N)
  place(0,top,0);place(LAST,bottom,1)
  return search(2,T-wt[top]-wt[bottom])
}
function *edges() {
  // x, y count empty sites as set bits. Try all orientations then keep
  // the lexicographically least under the two axis reversals.
  for(let x=0;x<M;x++) if(x<=rev[x] && wt[x]<=H){
    for(let y=x;y<M;y++) {
      if(wt[y]>H || rev[y]<x || (x===rev[x] && rev[y]<y)) continue
      const e=wt[x&corners]+wt[y&corners]
      if(e===0) continue
      const k=wt[x]+wt[y]
      if(4*k-e>4*H) continue
      // Count all ways to meet BOTH upper limits on each side.
      // Empty sites at the left and right corners already belong to x or y.
      let cap=0
      for(const end of [1,1<<LAST]) {
        let m=-1
        for(let holes=0;holes<=12;holes++) {
          const L=holes+wt[x&end]+wt[y&end]
          if(L+wt[x]-wt[x&end]<=H && L+wt[y]-wt[y&end]<=H)m=holes
        }
        if(m<0){cap=-1;break}
        cap+=m
      }
      if(cap>=k-e)yield [full^x,full^y,k-e]
    }
  }
}
// END KERNEL

function main() {
  const args=process.argv.slice(3)
  if (args.length && (args.length!==2 || args[0]!=='--part' || !/^[1-9]\d*\/[1-9]\d*$/.test(args[1]))) {
    throw new Error("Use node corners.mjs 118 --part 1/512 or omit --part for a full run.")
  }
  const [part,count]=(args[1]||'1/1').split('/').map(Number)
  assert(1<=part && part<=count && count<=4096)
  assert(possible(1,2,2))
  assert(!possible(full,2,196))
  let seen=0,checked=0,first=null,last=null
  const totals=Array(8).fill(0)
  for (const [t,b,j] of edges()) {
    if (seen++ % count !== part-1)continue
    if(!first)first=[t,b]
    last=[t,b]
    if(possible(t,b,TARGET)) {
      console.log('Survivor under relaxed side constraints',t,b,Array.from(selected))
      throw new Error('No upper bound certified.')
    }
    totals[j]++
    if(++checked%10000===0)console.log('Excluded',checked)
  }
  if(TARGET===118)assert.equal(seen,161864)
  assert(checked>0)
  console.log(JSON.stringify({target:TARGET,part,count,seen,checked,totals,first,last}))
  console.log(count===1 ? 'Assuming a(13) <= 98, a(14) <= '+(TARGET-1)
                       : 'Partial check only. All shares must pass to exclude the target.')
}
main()
