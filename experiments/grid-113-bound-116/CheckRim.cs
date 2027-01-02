// Relay Math + Codex. Small deterministic work units for the 14x14 grid.
// Uses only the built-in runtime. The separate 13x13 <= 98 result is an INPUT.
// Bit 0 means column 1. Rows are indexed from 0 through 13 in the source.
// Never run the entire experiment to test just one shard.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;

public static class Rim {
  const int N=14, Last=13, M=1<<N, Full=M-1, Left=1, Right=1<<Last;
  static readonly int[] Size=new int[M], Flip=new int[M];
  static readonly int[] First=new int[N+2], Index=new int[N+1];
  static readonly int[] Assignment=new int[N];
  static int[] Value;
  static ulong[] All;
  static ulong[][][] Filter = new ulong[N][][];
  static ulong[][] EdgeFilter=new ulong[16][];
  static long nodes;
  static long drops;
  static int Target;
  static Stopwatch clock;
  static readonly uint[] bitPosition=new uint[64];
  static int count(ulong t) {
     t=t-((t>>1)&0x5555555555555555UL);
     t=(t&0x3333333333333333UL)+((t>>2)&0x3333333333333333UL);
     return (int)(unchecked(((t+(t>>4))&0x0F0F0F0F0F0F0F0FUL)*0x0101010101010101UL)>>56);
  }
  static int low(ulong x) {
    return (int)bitPosition[unchecked((x&(~x+1))*0x03F79D71B4CB0A89UL)>>58];
  }
  // A domain contains all still-possible rows at its current maximum size.
  // Only nonempty words for that size are recorded. Lower levels are rebuilt
  // from all previously placed masks if the upper level becomes empty.
  class Layer {
    public int size, bits, n;
    public readonly int[] ind=new int[56];
    public readonly ulong[] data=new ulong[56];
    public void Clear(int k) { bits=0; n=0; size=k; }
    public void Add(int ix,ulong x) { ind[n]=ix;data[n++]=x;bits+=count(x); }
    public void Intersect(Layer src,ulong[] can,ulong[] side){
      Clear(src.size);
      if(side==null){
        for(int j=0;j<src.n;j++){
          int w=src.ind[j]; ulong x=can[w]&src.data[j]; if(x!=0) Add(w,x);
        }
      }else{
        for(int j=0;j<src.n;j++){
          int w=src.ind[j]; ulong x=can[w]&src.data[j]&side[w]; if(x!=0)Add(w,x);
        }
      }
    }
  }
  // No branch can make more than 12 placements or lower caps by more than
  // 12*14 in total, since all lower branches strictly decrease that cap.
  static readonly Layer[][] L=new Layer[181][];
  static readonly Layer[][] Scratch=new Layer[181][];
  static readonly ulong[][][] Rules=new ulong[N][][];
  static void initMasks(){
    for(int i=0;i<64;i++)bitPosition[unchecked((1UL<<i)*0x03F79D71B4CB0A89UL)>>58]=(uint)i;
    for(int i=0;i<64;i++)if(low(1UL<<i)!=i)throw new Exception("Bit index");
    for(int a=1;a<M;a++) {
       Size[a]=Size[a>>1]+(a&1);
       Flip[a]=(Flip[a>>1]>>1)|((a&1)<<13);
       if(Size[a]!=count((ulong)a))throw new Exception("Population");
    }
  }
  static void init(){
    initMasks();
    int nw=0;
    for(int k=0;k<=14;k++){
       First[k]=nw; Index[k]=64*nw;
       int n=0;for(int a=0;a<M;a++)if(Size[a]==k)n++;
       if(n>56*64)throw new Exception("Layer");
       nw+=(n+63)/64;
    }
    First[15]=nw; Value=new int[nw*64];All=new ulong[nw];
    for(int i=0;i<M;i++){
       int j=Index[Size[i]]++;
       Value[j]=i;All[j>>6]|=1UL<<(j&63);
    }
    for(int b=0;b<16;b++){
       var x=EdgeFilter[b]=new ulong[nw];
       for(int j=0;j<Value.Length;j++){
          int t=Value[j];
          if(((b&1)==0||(t&Left)!=0)&&((b&2)==0||(t&Right)!=0)&&
             ((b&4)==0||(t&Left)==0)&&((b&8)==0||(t&Right)==0))
               x[j>>6]|=1UL<<(j&63);
       }
    }
    // For each separation, masks using the same pairs of columns have
    // the same effect. Share their compatibility table.
    for(int d=1;d<N;d++){
       var known=new ulong[1<<(N-d)][];
       Filter[d]=new ulong[M][];
       for(int i=0;i<M;i++){
          int sig=i&(i>>d);
          if(known[sig]==null){
            var ok=known[sig]=new ulong[nw];
            for(int j=0;j<Value.Length;j++){
               int a=Value[j];
               if((sig&a&(a>>d))==0)ok[j>>6]|=1UL<<(j&63);
            }
            for(int w=0;w<nw;w++)ok[w]&=All[w];
          }
          Filter[d][i]=known[sig];
       }
    }
    for(int i=0;i<N;i++)Rules[i]=new ulong[N][];
    for(int i=0;i<L.Length;i++){
       L[i]=new Layer[N];
       Scratch[i]=new Layer[N];
       for(int j=1;j<Last;j++)Scratch[i][j]=new Layer();
    }
  }
  static int distance(int i,int j){return i<j?j-i:i-j;}
  static int maskForEdges(int remaining,int left,int right,int minH){
    if(left<0||right<0||minH>Math.Min(remaining,left)+Math.Min(remaining,right))return -1;
    if(remaining==0)return 0;
    int code=(left==0?1:0)|(right==0?2:0);
    if(minH-Math.Min(remaining,right)==remaining)code|=4;
    if(minH-Math.Min(remaining,left)==remaining)code|=8;
    return code;
  }
  static bool make(Layer dst,int row,int cap,int min,int used,int sideCode){
     var r=Rules[row];
     var t=r[0];var b=r[1];var h=EdgeFilter[sideCode];
     for(int k=cap;k>=min;k--){
        dst.Clear(k);
        for(int w=First[k];w<First[k+1];w++){
           ulong candidates=t[w]&b[w]&h[w];
           if(candidates==0)continue;
           for(int j=2;j<used&&candidates!=0;j++)candidates&=r[j][w];
           if(candidates!=0)dst.Add(w,candidates);
        }
        if(dst.n!=0)return true;
     }
     return false;
  }
  static void put(int i,int x,int used,int free) {
     Assignment[i]=x;
     for(int j=1;j<Last;j++)if((free&(1<<j))!=0) Rules[j][used]=Filter[distance(i,j)][x];
  }
  static bool search(int depth,int used,int free,int slack,int left,int right,int minH,int sideCode){
     nodes++;
     if(free==0)return minH<=0 && slack>=0;
     var cur=L[depth];var next=L[depth+1];var temp=Scratch[depth+1];
     int pick=0,small=1<<28,best=-1;
     for(int j=1;j<Last;j++)if((free&(1<<j))!=0){
        var a=cur[j];
        if(a.bits<small || (a.bits==small && a.size>best)){pick=j;small=a.bits;best=a.size;}
     }
     int rest=free^(1<<pick);
     var choices=cur[pick];
     for(int block=0;block<choices.n;block++){
        ulong set=choices.data[block];
        int offset=choices.ind[block]<<6;
        while(set!=0){
           int x=Value[offset+low(set)];
           set&=set-1;
           int loseL=1-(x&Left),loseR=1-(x>>Last);
           int newCode=maskForEdges(Last-used,left-loseL,right-loseR,minH-loseL-loseR);
           if(newCode<0)continue;
           put(pick,x,used,rest);
           var side=newCode==sideCode?null:EdgeFilter[newCode];
           int budget=slack;
           for(int j=1;j<Last;j++)if((rest&(1<<j))!=0){
              var a=cur[j];
              var f=Rules[j][used];
              if(side==null && (x&(x>>distance(pick,j)))==0){next[j]=a;continue;}
              var candidate=temp[j];
              candidate.Intersect(a,f,side);
              if(candidate.n==0){
                 drops++;
                 if(budget==0||!make(candidate,j,a.size-1,Math.Max(0,a.size-budget),used+1,newCode)){budget=-1;break;}
                 budget-=a.size-candidate.size;
              }
              next[j]=candidate;
           }
           if(budget>=0&&search(depth+1,used+1,rest,budget,left-loseL,right-loseR,minH-loseL-loseR,newCode))return true;
        }
     }
     // All remaining choices on this row are lighter than best.
     if(slack==0||best==0)return false;
     var lowered=temp[pick];
     if(!make(lowered,pick,best-1,Math.Max(0,best-slack),used,sideCode))return false;
     for(int j=1;j<Last;j++)next[j]=cur[j];
     next[pick]=lowered;
     return search(depth+1,used,free,slack-(best-lowered.size),left,right,minH,sideCode);
  }
  static bool reaches(int top,int bottom,int left,int right,int h,int target) {
     int free=(1<<13)-2; // bits 1..12
     if(((top&bottom)&Left)!=0&&((top&bottom)&Right)!=0)return false;
     int code=maskForEdges(12,left,right,h);
     if(code<0)return false;
     put(0,top,0,free);put(13,bottom,1,free);
     int budget=Size[top]+Size[bottom]-target;
     for(int i=1;i<Last;i++){
        var layer=L[0][i]=Scratch[0][i];
        if(!make(layer,i,14,0,2,code))return false;
        budget+=layer.size;
     }
     if(budget<0)return false;
     return search(0,2,free,budget,left,right,h,code);
  }
  static void verify(int target){
    int n=0;
    for(int i=0;i<N;i++){
       int a=Assignment[i];n+=Size[a];
       for(int j=0;j<i;j++){
          int v=a&Assignment[j];
          if((v&(v>>(i-j)))!=0)throw new Exception("Forbidden square in witness");
       }
    }
    if(n<target)throw new Exception("Incorrect population");
  }
  static void sanity(){
     if(reaches(Full,Full,12,12,0,1)||reaches(0,0,0,0,0,169))throw new Exception("Bad bound");
     // Cheap tests with deliberately loose or impossible side counts.
     if(!reaches(8042,5566,7,7,6,112))throw new Exception("Control A");
     verify(112);
     if(!reaches(5566,14186,7,7,7,112))throw new Exception("Control B");
     verify(112);
     if(reaches(0,0,1,2,4,10))throw new Exception("Missing holes");
     Console.WriteLine("Two 112-point controls and three negative tests OK");
  }
  static void Main(string[] args){
    try{Process.GetCurrentProcess().PriorityClass=ProcessPriorityClass.BelowNormal;}catch(Exception){}
    bool onlyInputs=args.Length==2&&args[1]=="--boundaries";
    if(args.Length<1||(args.Length==2&&!onlyInputs)||args.Length>4)throw new ArgumentException("target [part shares [max-checked]]");
    Target=int.Parse(args[0]);
    if(Target<116||Target>121)throw new ArgumentException("Use 116..121");
    int part=args.Length>=3?int.Parse(args[1]):1;
    int shards=args.Length>=3?int.Parse(args[2]):1;
    int max=args.Length==4?int.Parse(args[3]):int.MaxValue;
    if(shards<1||part<1||part>shards||max<1)throw new ArgumentException("Invalid shard");
    if(onlyInputs)initMasks();else{init();sanity();}
    int H=125-Target;
    int seen=0,tested=0;
    long[] totals=new long[16],work=new long[16];
    clock=Stopwatch.StartNew();
    nodes=drops=0;
    long nextMark=30000;
    int maxT=0,maxB=0;long worst=0;
    for(int x=0;x<M;x++)if(Flip[x]>=x&&Size[x]<=H){
       int t=Size[x];
       for(int y=x;y<M;y++){
          if(Size[y]>H||Flip[y]<x||(Flip[y]==x&&Flip[x]<y)||(Flip[x]==x&&Flip[y]<y))continue;
          int E=Size[x&(Left|Right)]+Size[y&(Left|Right)];
          if(E==0)continue;
          int b=Size[y];
          int h=t+b-E;
          int left=H-Math.Max(t+(y&1),b+(x&1));
          int right=H-Math.Max(t+(y>>13),b+(x>>13));
          if(left<0||right<0||left+right<h)continue;
          if(seen++%shards!=part-1||tested>=max)continue;
          if(onlyInputs){
              Console.WriteLine("{0},{1},{2},{3},{4}",Full^x,Full^y,left,right,h);
              tested++;continue;
          }
          long n=nodes;
          if(reaches(Full^x,Full^y,left,right,h,Target)){
              verify(Target);
              Console.WriteLine("SURVIVOR "+String.Join(",",Assignment));
              throw new Exception("Cannot infer bound");
          }
          if(nodes-n>worst){maxT=x^Full;maxB=y^Full;worst=nodes-n;}
          tested++;totals[h]++;work[h]+=nodes-n;
          if(clock.ElapsedMilliseconds>nextMark){
             Console.WriteLine("progress {0} of {1} seen, {2} nodes in {3} ms. Largest {4},{5} with {6}",tested,seen,nodes,clock.ElapsedMilliseconds,maxT,maxB,worst);
             nextMark=clock.ElapsedMilliseconds+60000;
          }
       }
    }
    if((Target==118&&seen!=161864)||(Target==117&&seen!=488996))throw new Exception("Unexpected boundary count: "+seen);
    if(tested!=Math.Min(max,(seen+shards-part)/shards))throw new Exception("Missing boundaries");
    if(onlyInputs)return;
    Console.WriteLine("target {0} part {1}/{2} run {3}/{4}, nodes {5}, drops {6}, ms {7}",Target,part,shards,tested,seen,nodes,drops,clock.ElapsedMilliseconds);
    Console.WriteLine("by h: "+String.Join(",",totals));
    Console.WriteLine("nodes: "+String.Join(",",work));
    Console.WriteLine("Most nodes at "+maxT+","+maxB+" count "+worst);
    Console.WriteLine(tested>0&&tested==seen?"All excluded. Assumes 13x13 <= 98.":"Partial work only.");
  }
}
