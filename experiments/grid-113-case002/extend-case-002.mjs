/* Case 002 of https://relaymath.com/challenge-grid-113.html?case=2#lab
   A question from Dragon on ANP2: https://anp2.com/e/a2fca639b2e1b65fc49f081faf33ddf52a93a9b8abac97c050965ab57af2e80d#focus
   Can an optimal choice for six rows prevent a better choice for seven?
   Offline, standard Node.js. Run: node extend-case-002.mjs
   All row and column labels start at 1. No queue or network access. */
import assert from 'node:assert/strict';

const N = 14;
const fixed = {2:'01010110011110', 5:'11001111101011', 7:'01111100110111'};
const core = [4,10,3,8,9,1];
const size = new Uint8Array(1 << N);
const pair = Array.from({length:N}, () => new Uint16Array(1 << N));
for (let x = 0; x < 1 << N; ++x) {
  for (let j=0; j<N; ++j) if (x & (1<<j)) {
    ++size[x];
    for (let i=0; i<j; ++i) if (x & (1<<i)) pair[j-i][x] |= 1<<i;
  }
}
// For rows at distance d the same horizontal pair at distance d is forbidden.
const board = new Int32Array(N+1).fill(-1);
for (const [r,s] of Object.entries(fixed)) board[r]=parseInt([...s].reverse().join(''),2);
function fits(i,x) {
  for (let r=1; r<=N; ++r) {
    if (board[r] < 0 || r===i) continue;
    const p = pair[Math.abs(i-r)];
    if (p[board[r]] & p[x]) return false;
  }
  return true;
}
const choices = {};
for (const i of [...core,6,11]) {
  choices[i] = Array.from(size.keys()).filter(x => fits(i,x)).sort((a,b)=>size[b]-size[a]);
}
const cap = i => size[choices[i][0]];
assert.deepEqual([...core,6,11].map(cap),[9,9,8,8,8,8,8,8]);

function checkGrid(total) {
  // Direct corner check independent of the search's row-pair masks.
  const has = (r,c) => board[r]>=0 && !!(board[r] & (1<<(c-1)));
  let n=0;
  for (let r=1; r<=N; ++r) for (let c=1; c<=N; ++c) if (has(r,c)) {
    ++n;
    for (let d=1; r+d<=N && c+d<=N; ++d)
      assert(!(has(r,c+d) && has(r+d,c) && has(r+d,c+d)));
  }
  assert.equal(n,total+28);
}
function best(i) { return size[choices[i].find(x => fits(i,x))]; }

// Enumerate all layouts above a cutoff. A remaining row's individual maximum
// is optimistic since two as-yet unchosen rows could conflict.
function visit(k,need,accept) {
  if (k===core.length) {
    if (need<=0) accept(Math.abs(need));
    return;
  }
  let floor=need;
  for (let t=k+1; t<core.length; ++t) floor-=best(core[t]);
  const i=core[k];
  for (const x of choices[i]) {
    if (size[x]<floor) break;
    if (!fits(i,x)) continue;
    board[i]=x;
    visit(k+1,need-size[x],accept);
    board[i]=-1;
  }
}
const winners=[];
visit(0,44,excess=>{
  assert.equal(excess,0);
  checkGrid(44);
  winners.push(core.map(i=>board[i]));
});
assert.equal(winners.length,428);
console.log('Six-row maximum 44. Distinct layouts at 44:',winners.length);
const histogram = {};
const examples = {};
const columnList = x => Array.from({length:N},(_,j)=>j+1).filter(c=>x & (1<<(c-1)));
function keep(i,base,x) {
  const previous=board[i];
  board[i]=x;
  checkGrid(base+size[x]);
  examples[i+'-'+base] ??= Object.fromEntries([...core,i].map(r=>[r,columnList(board[r])]));
  board[i]=previous;
}
for (const j of [6,11]) {
  const counts = {};
  let kept=0, sacrificed=0;
  for (const layout of winners) {
    core.forEach((r,k)=>{board[r]=layout[k]});
    const high=best(j);
    counts[high]=(counts[high]||0)+1;
    assert(high<=7); // No 44+8.
    if (high===7) for (const x of choices[j]) {
      if (size[x]<7) break;
      if (fits(j,x)) { keep(j,44,x); ++kept; }
    }
  }
  for (const r of core) board[r]=-1;
  // Every other way to reach 51 must put 8 points in the new row and
  // 43 on the core. A core with 42 or fewer cannot reach the target.
  for (const x of choices[j]) {
    if (size[x]<8) break;
    board[j]=x;
    visit(0,43,excess=>{
      assert.equal(excess,0);
      ++sacrificed;
      keep(j,43,x);
    });
    board[j]=-1;
  }
  histogram[j]=counts;
  console.log('Add row',j,'max additions at 44',counts,'51 via 44+7:',kept,'via 43+8:',sacrificed);
  assert.deepEqual([kept,sacrificed], j===6?[10,2]:[0,75]);
}
assert.deepEqual(histogram,{6:{4:2,5:320,6:101,7:5},11:{5:14,6:414}});
console.log('51-point witnesses by extra row and six-row subtotal:', JSON.stringify(examples));
