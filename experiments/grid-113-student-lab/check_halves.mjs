/* Independent case 002 check. Each horizontal pair is indexed by start and distance. */
import assert from 'node:assert/strict';
const pins={2:"01010110011110",5:"11001111101011",7:"01111100110111"};
const n=1<<14,pop=new Uint8Array(n),edges=Array.from({length:14},()=>new Uint16Array(n));
for(let m=0;m<n;m++)for(let j=0;j<14;j++)if((1<<j)&m){
  pop[m]++;
  for(let i=0;i<j;i++)if((1<<i)&m)edges[j-i][m]|=1<<i;
}
const bits=s=>parseInt([...s].reverse().join(''),2);
const row=new Int32Array(15).fill(-1);
function fits(i,m){
  for(let j=1;j<=14;j++)if(row[j]>=0 && i!==j){
    const E=edges[Math.abs(i-j)];
    if(E[m]&E[row[j]])return false;
  }
  return true;
}
for (const [i,s] of Object.entries(pins)) row[i]=bits(s);
const choices={};
for(let i=1;i<=14;i++){
  const fixed=Math.max(0,row[i]);
  choices[i]=Array.from(pop.keys()).filter(m=>(m&fixed)===fixed&&fits(i,m)).sort((m,k)=>pop[k]-pop[m]);
}
const result=[];
for(const [rows,target,pivot,num] of [[[4,10,6,8,9,3,1],51,8,12],[[5,2,7,13,14,11,12],62,7,9]]){
  const answers=[];
  function visit(k,t){
    if(k===rows.length){
      assert.equal(t,0);
      assert.equal(row[pivot]&3,3);
      answers.push(rows.map(i=>row[i]));
      return;
    }
    let floor=t;
    for(let l=k+1;l<rows.length;l++){
      const r=rows[l],top=choices[r].find(m=>fits(r,m));
      if(top===undefined)return;
      floor-=pop[top];
    }
    const i=rows[k], old=row[i];
    for(const m of choices[i]){
      if(pop[m]<floor)break;
      if(!fits(i,m))continue;
      row[i]=m;
      visit(k+1,t-pop[m]);
      row[i]=old;
    }
  }
  visit(0,target);
  assert.equal(answers.length,num);
  console.log(rows.join(','), target, answers.length, 'pivot',pivot,'uses columns 1,2');
  result.push(answers);
}
console.log('Case 002: 108 incompatible pairs, hence at most 112 points.');
