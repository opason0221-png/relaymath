/* Finite firing squad check. A blank has a fresh independent output on every use.
   Works as a worker, or as a CommonJS module for the offline checks. */
'use strict';
const Gap=(()=>{
  const symbols='LGABF*',work=15,fire=16,wall=32,any=31;
  const sizes=[75,71,75,74,74,73,75,71,71,72,73,77,76,73,77];
  const dropped='*GG AA* AB* AL* BBB BBL BG* BGL GAA GAG GBG GG* GGA GGB GL* GLG LBG LG* LGG LLA LLG'.split(' ');
  const fixed=['LLL','LL*'];
  const smaller=[...dropped,'LAA'].sort();
  function check(b){if(!b)throw Error('Unexpected table or result. Check the source revision.')}
  function parse(main,other){
    const lines=x=>x.trim().split(/\r?\n/).filter(r=>r&&!r.startsWith('#'));
    const words=lines(main);check(words.shift()==='k 5');
    const all=[words.map(r=>r.trim().split(/\s+/).join('')),...lines(other).map(r=>r.trim().replaceAll('=','').split(/\s+/))];
    check(all.length===15);
    return all.map((entries,i)=>{
      const table={};
      for(const s of entries){
        const k=s.slice(0,3);
        check(/^[*LGAB][LGAB][*LGAB][LGABF]$/.test(s)&&!table[k]);
        table[k]=s[3];
      }
      check(Object.keys(table).length===sizes[i]&&fixed.every(k=>table[k]==='L'));
      return table;
    });
  }
  const bits=Array.from({length:33},(_,m)=>Array.from({length:6},(_,i)=>i).filter(i=>m&(1<<i)));
  function compile(table){
    const grid=new Uint8Array(216).fill(any);
    for(const [k,v] of Object.entries(table)){
      const [x,y,z]=[...k].map(ch=>symbols.indexOf(ch));
      grid[x*36+y*6+z]=1<<symbols.indexOf(v);
    }
    return grid;
  }
  function run(grid,n,controls=false,limit=3,pin=null){
    const C=2*n-2, stride=n+2, data=new Uint8Array((C+1)*stride);
    data.fill(work);data.fill(1,0,stride);data[1]=2;data.fill(fire,C*stride);
    for(let p=0;p<data.length;p+=stride)data[p]=data[p+stride-1]=wall;
    if(pin){
      const [t,i,v]=pin;
      check(Number.isInteger(t)&&t>0&&t<C&&Number.isInteger(i)&&i>=1&&i<=n&&symbols.slice(0,4).includes(v)&&v.length===1);
      data[t*stride+i]=1<<symbols.indexOf(v);
    }
    for(let pass=1;pass<=limit;pass++){
      const reverse=pass%2===0;
      let changed=false;
      for(let t=reverse?C:1;t>=1&&t<=C;t+=reverse?-1:1){
        for(let i=1;i<=n;i++){
          const p=(t-1)*stride+i, q=p+stride;
          let L=0,M=0,R=0,V=0;
          for(const l of bits[data[p-1]])for(const c of bits[data[p]])for(const r of bits[data[p+1]]){
            const possible=grid[36*l+6*c+r];
            if(controls&&pass===1)check(possible!==any);
            const v=possible&data[q];
            if(!v)continue;
            L|=1<<l;M|=1<<c;R|=1<<r;V|=v;
          }
          if(!V)return [pass,t,i];
          if(pass>1){
            if(L!==data[p-1]||M!==data[p]||R!==data[p+1]||V!==data[q])changed=true;
            data[p-1]=L;data[p]=M;data[p+1]=R;
          }
          data[q]=V;
        }
      }
      if(controls||pass>1&&!changed)break;
    }
    return null;
  }
  function checkSet(table,omit,limit=3,pin=null){
    check(Array.isArray(omit)&&new Set(omit).size===omit.length&&omit.every(k=>typeof k==='string'&&Object.hasOwn(table,k)&&!fixed.includes(k)));
    const subset={...table};
    for(const k of omit)delete subset[k];
    return run(compile(subset),22,false,limit,pin);
  }
  function minimum(table){
    const result=[];
    for(const [passes,omit] of [[3,dropped],[Infinity,smaller]]){
      const hit=checkSet(table,omit,passes);
      check(hit&&hit[0]===(passes===3?3:5));
      const need=Object.keys(table).filter(k=>fixed.includes(k)||!checkSet(table,[k],passes));
      check(need.length===73-omit.length&&need.every(k=>!omit.includes(k)));
      result.push({passes:passes===3?3:'stable',minimum:need.length,omit,hit});
    }
    return result;
  }
  function experiment(table,omit,split){
    const hit=checkSet(table,omit,Infinity);
    const branches=[];
    if(!hit&&split)for(const v of 'LGAB')branches.push([v,checkSet(table,omit,Infinity,[...split,v])]);
    return {hit,branches,split};
  }
  function audit(tables){
    const rows=[];
    tables.forEach((tab,id)=>{
      const d=compile(tab);
      for(let n=2;n<=21;n++)check(!run(d,n,true));
      for(let n=22;n<=46;n++){
        const hit=run(d,n);
        check(hit);rows.push([id,n,...hit]);
      }
    });
    check(rows.filter(r=>r[2]!==1).map(r=>r.slice(0,2).join('/')).join(',')==='13/22,13/23');
    return rows;
  }
  return {parse,compile,run,checkSet,audit,dropped,fixed,minimum,smaller,experiment};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Gap;
if(typeof self!=='undefined'&&typeof window==='undefined'){
  let tables;
  self.onmessage=({data})=>{
    try{
      if(!tables)tables=Gap.parse(data.main,data.other);
      if(data.op==='all')self.postMessage({op:'all',rows:Gap.audit(tables),bounds:Gap.minimum(tables[13])});
      else if(data.op==='load')self.postMessage({op:'load',table:tables[13],omit:Gap.smaller,...Gap.experiment(tables[13],Gap.smaller,null)});
      else if(data.op==='test')self.postMessage({op:'test',omit:data.omit,...Gap.experiment(tables[13],data.omit,data.split)});
    }catch{self.postMessage({op:'error'});}
  };
}
