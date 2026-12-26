// Same society simulated at three levels of detail:
//  P: every person (age, sex, spouse, household, village)
//  G: every village as a group (counts by sex, age, marital status; random draws)
//  A: every village as one number (growth as a function of crowding, random noise)
// Yearly steps. Rates: natural fertility and high mortality as before 1800.
// Usage: prog MODEL villages villagesize years reps seed plagueyear householdplague
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
static uint64_t s[4];
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static inline uint64_t nxt(void){uint64_t r=rotl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45);return r;}
static void seed(uint64_t x){for(int i=0;i<4;i++){x+=0x9e3779b97f4a7c15ULL;uint64_t z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;s[i]=z^(z>>31);}}
static inline double U(void){return (nxt()>>11)*(1.0/9007199254740992.0);}
static double gauss(void){double u=U()+1e-300,v=U();return sqrt(-2*log(u))*cos(6.283185307179586*v);}
static int binom(int n,double p){ if(n<=0||p<=0)return 0; if(p>=1)return n; if(n<40){int k=0;for(int i=0;i<n;i++)k+=U()<p;return k;}
  double m=n*p,sd=sqrt(m*(1-p)); if(m<12||n*(1-p)<12){ // waiting time method
    int flip=p>0.5; double q=flip?1-p:p; double lq=log1p(-q); int k=0; double sum=0; for(;;){ sum+=log(U()+1e-300)/(n-k); if(sum<lq)break; k++; if(k>=n)break;} return flip?n-k:k;}
  int k=(int)floor(m+sd*gauss()+0.5); return k<0?0:k>n?n:k;}
#define AM 90
static double q0(int a){ if(a==0)return .20; if(a<5)return .040; if(a<15)return .0085; if(a<50)return .0125; if(a<60)return .026; if(a<70)return .055; if(a<80)return .12; if(a<AM-1)return .25; return 1;}
static double fert(int a){ if(a<15||a>=50)return 0; if(a<20)return .32; if(a<25)return .42; if(a<30)return .39; if(a<35)return .34; if(a<40)return .27; if(a<45)return .13; return .02;}
// response to crowding x = people / food capacity in this year
static double mortf(double x){ double e=x-0.75; return 1+(e>0?0.9*e:0.15*e)+ (x>1.25?2.5*(x-1.25):0);}
static double marrf(double x){ double m=1.75-0.95*x; return m<0.15?0.15:m>1.6?1.6:m; }
static double HF(int a){ return a<17?0:a<20?.06:a<35?.13:a<45?.05:0;}   // chance a single woman marries in a year
static double HW(int a){ return a<45&&a>=17?.09:0;}                      // widow marries again
#define ELIGM(a) ((a)>=20&&(a)<60)
static double harvest(double *z){ *z=0.3*(*z)+0.10*gauss(); double h=exp(*z); return h; }
static int agelink=1; static double fixx=0;
#define WT(a) (agelink?q0((a)<85?(a)+2:87):1.0)
static double psev; // share of people killed by plague
static double PH=.80,QH=.75,CF=.75; // household hit, member hit, dies

typedef struct{uint8_t age,sex,st;int16_t v;int32_t sp,hh;}Per;

static void init_counts(int V,int sz,int (*F)[AM][3],int (*M)[AM][3]){
  double l[AM],S=0; double x=1; for(int a=0;a<AM;a++){l[a]=x;S+=x;x*=1-q0(a);}
  for(int v=0;v<V;v++){memset(F[v],0,sizeof F[v]);memset(M[v],0,sizeof M[v]);
    for(int i=0;i<sz;i++){ double u=U()*S;int a=0;while(a<AM-1&&u>l[a]){u-=l[a];a++;} int sex=i&1;
      if(sex)F[v][a][0]++; else M[v][a][0]++; } }
}
int main(int c,char**v){
  char model=v[1][0]; int V=atoi(v[2]),sz=atoi(v[3]),Y=atoi(v[4]),R=atoi(v[5]); uint64_t sd=atoll(v[6]); int py=atoi(v[7]); int hhp=atoi(v[8]); if(c>9)agelink=atoi(v[9]); if(getenv("FIXX"))fixx=atof(getenv("FIXX"));
  psev=PH*QH*CF; double *cap=malloc(V*sizeof(double));
  int (*F)[AM][3]=malloc(V*sizeof *F),(*M)[AM][3]=malloc(V*sizeof *M);
  clock_t t0=clock(); double pyears=0;
  for(int rep=0;rep<R;rep++){ seed(sd*1000003ULL+rep); double z=0; for(int i=0;i<V;i++)cap[i]=sz;
    // harvest series identical for all models at same seed: drawn from own stream
    double *H=malloc(Y*sizeof(double)); for(int y=0;y<Y;y++)H[y]=harvest(&z);
    seed(sd*7777777ULL+rep+ (uint64_t)model*99991);
    int *N=calloc(V,sizeof(int)); int preplague=0,postplague=0,at50=0;
    if(model=='P'){
      long capn=(long)V*sz*4+10000; Per *P=malloc(capn*sizeof(Per)); long n=0; int hh=0; init_counts(V,sz,F,M);
      for(int i=0;i<V;i++)for(int a=0;a<AM;a++){for(int k=0;k<F[i][a][0];k++){P[n]=(Per){a,1,0,i,-1,hh++};n++;}for(int k=0;k<M[i][a][0];k++){P[n]=(Per){a,0,0,i,-1,hh++};n++;}}
      long *map=malloc(capn*sizeof(long)); long *eM=malloc(capn*sizeof(long)); uint8_t *dead=malloc(capn);
      int burn=120; double zb=0;
      for(int y=-burn;y<Y;y++){ double h=y<0?harvest(&zb):H[y]; memset(N,0,V*sizeof(int)); for(long i=0;i<n;i++)N[P[i].v]++;
        if(y>=0)pyears+=n;
        // marriages
        long nm=0,nw=0; for(long i=0;i<n;i++){ if(P[i].sex==0&&P[i].st!=1&&ELIGM(P[i].age))eM[nm++]=i; }
        double want=0; for(long i=0;i<n;i++) if(P[i].sex==1&&P[i].st!=1){ want+= (P[i].st==0?HF(P[i].age):HW(P[i].age))*marrf(N[P[i].v]/(cap[P[i].v]*h)); }
        double av= want>0? fmin(1,0.5*nm/want):0; (void)nw;
        for(long i=0;i<n;i++) if(P[i].sex==1&&P[i].st!=1){ double p=(P[i].st==0?HF(P[i].age):HW(P[i].age))*marrf(N[P[i].v]/(cap[P[i].v]*h))*av; if(p>0&&U()<p&&nm>0){ long k=(long)(U()*nm); long m=eM[k]; eM[k]=eM[--nm]; P[i].st=P[m].st=1; P[i].sp=m;P[m].sp=i; int hid= P[m].st==2?P[m].hh:hh++; P[m].hh=hid; P[i].hh=hid; P[i].v=P[m].v; } }
        // births
        long n0=n; for(long i=0;i<n0;i++) if(P[i].sex==1&&P[i].st==1){ double f=fert(P[i].age); if(f>0&&U()<f){ if(n<capn){P[n]=(Per){0,(uint8_t)(U()<0.488),0,P[i].v,-1,P[i].hh};n++;} } }
        // deaths
        memset(dead,0,n); double *mm=malloc(V*sizeof(double)); for(int i=0;i<V;i++)mm[i]=mortf(N[i]/(cap[i]*h));
        for(long i=0;i<n;i++){ double q=q0(P[i].age)*mm[P[i].v]; if(U()<q)dead[i]=1; }
        if(y==py){ preplague=0; for(long i=0;i<n;i++)preplague+=!dead[i]; if(hhp){ uint8_t *hit=malloc(hh); for(int i=0;i<hh;i++)hit[i]=U()<PH; for(long i=0;i<n;i++) if(hit[P[i].hh]&&U()<QH*CF)dead[i]=1; free(hit);} else for(long i=0;i<n;i++) if(U()<psev)dead[i]=1; postplague=0; for(long i=0;i<n;i++)postplague+=!dead[i]; }
        free(mm);
        for(long i=0;i<n;i++) if(dead[i]&&P[i].st==1&&P[i].sp>=0&&!dead[P[i].sp]){ P[P[i].sp].st=2; P[P[i].sp].sp=-1; }
        long k=0; for(long i=0;i<n;i++) if(!dead[i])map[i]=k++; k=0; for(long i=0;i<n;i++) if(!dead[i]){ Per q=P[i]; if(q.st==1)q.sp=map[q.sp]; if(q.age<AM-1)q.age++; P[k++]=q; } n=k;
        if(y==py+50)at50=n;
        if(hh>200000000)hh=0;
      }
      memset(N,0,V*sizeof(int)); for(long i=0;i<n;i++)N[P[i].v]++; free(P);free(map);free(eM);free(dead);
    } else if(model=='G'){
      init_counts(V,sz,F,M); int burn=120; double zb=0; double *mm=malloc(V*sizeof(double)); double *wm=malloc(V*sizeof(double));
      for(int y=-burn;y<Y;y++){ double h=y<0?harvest(&zb):H[y]; long tot=0; for(int i=0;i<V;i++){int k=0;for(int a=0;a<AM;a++)for(int q=0;q<3;q++)k+=F[i][a][q]+M[i][a][q];N[i]=k;tot+=k;if(fixx>0)cap[i]=k/fixx/h; mm[i]=mortf(k/(cap[i]*h));} if(y>=0)pyears+=tot;
        double nm=0,want=0; for(int i=0;i<V;i++){ double g=marrf(N[i]/(cap[i]*h)); wm[i]=0; for(int a=17;a<60;a++){ want+=g*(HF(a)*F[i][a][0]+HW(a)*F[i][a][2]); if(ELIGM(a))wm[i]+=M[i][a][0]+M[i][a][2]; } nm+=wm[i]; }
        double av=want>0?fmin(1,0.5*nm/want):0;
        // brides leave their village and are spread over villages in proportion to single men
        int br[AM]={0}; long nb=0; for(int i=0;i<V;i++){ double g=marrf(N[i]/(cap[i]*h))*av; for(int a=17;a<45;a++){int k=binom(F[i][a][0],HF(a)*g);F[i][a][0]-=k;br[a]+=k;nb+=k;k=binom(F[i][a][2],HW(a)*g);F[i][a][2]-=k;br[a]+=k;nb+=k;} }
        double rest=nm; long left=nb; int bl[AM]; memcpy(bl,br,sizeof bl); long bleft=nb;
        for(int i=0;i<V&&left>0;i++){ int k=rest>0?binom((int)left,wm[i]/rest):0; if(k>(int)wm[i])k=(int)wm[i]; rest-=wm[i]; left-=k; // grooms
          int kk=k; double av2=wm[i]; for(int a=20;a<60&&kk>0;a++)for(int q=0;q<3;q+=2){ int e=M[i][a][q]; if(!e)continue; int g=av2>0?binom(kk,e/av2):0; if(g>e)g=e; av2-=e; M[i][a][q]-=g; M[i][a][1]+=g; kk-=g; if(kk<=0)break; }
          kk=k; for(int a=17;a<45&&kk>0;a++){ int g=bleft>0?binom(kk,(double)bl[a]/bleft):0; if(g>bl[a])g=bl[a]; bleft-=bl[a]; F[i][a][1]+=g; bl[a]-=g; kk-=g; }
          bleft=0; for(int a=17;a<45;a++)bleft+=bl[a]; for(int a=17;a<45&&kk>0;a++)while(bl[a]>0&&kk>0){F[i][a][1]++;bl[a]--;kk--;bleft--;} }
        for(int i=0;i<V;i++){ int nbf=0; for(int a=15;a<50;a++)nbf+=binom(F[i][a][1],fert(a));
          int dmf=0,dmm=0,nmf=0,nmm=0;
          for(int a=AM-1;a>=0;a--)for(int q=0;q<3;q++){ double p=fmin(1,q0(a)*mm[i]); if(y==py)p=1-(1-p)*(1-psev); int d=binom(F[i][a][q],p); F[i][a][q]-=d; if(q==1)dmf+=d; d=binom(M[i][a][q],p); M[i][a][q]-=d; if(q==1)dmm+=d; }
          for(int a=0;a<AM;a++){nmf+=F[i][a][1];nmm+=M[i][a][1];}
          // widowing: surviving wives of dead husbands and the other way round
          int target=(int)( (double)nmf*nmm/((double)nmf+dmf+1e-9) +0.5 ); if(target>nmf)target=nmf; if(target>nmm)target=nmm;
          int w=nmf-target; double rem=0; for(int a=15;a<AM;a++)rem+=F[i][a][1]*WT(a); for(int a=15;a<AM&&w>0;a++){int e=F[i][a][1]; if(!e)continue; int g=binom(w,rem>0?fmin(1,e*WT(a)/rem):1); if(g>e)g=e; rem-=e*WT(a); F[i][a][1]-=g;F[i][a][2]+=g;w-=g;}
          w=nmm-target; rem=0; for(int a=15;a<AM;a++)rem+=M[i][a][1]*WT(a); for(int a=15;a<AM&&w>0;a++){int e=M[i][a][1]; if(!e)continue; int g=binom(w,rem>0?fmin(1,e*WT(a)/rem):1); if(g>e)g=e; rem-=e*WT(a); M[i][a][1]-=g;M[i][a][2]+=g;w-=g;}
          for(int a=AM-1;a>0;a--)for(int q=0;q<3;q++){ if(a==AM-1){F[i][a][q]=F[i][a][q]+F[i][a-1][q];M[i][a][q]+=M[i][a-1][q];} else {F[i][a][q]=F[i][a-1][q];M[i][a][q]=M[i][a-1][q];} }
          int g=binom(nbf,.488); double p0=fmin(1,q0(0)*mm[i]); if(y==py)p0=1-(1-p0)*(1-psev); F[i][0][0]=0;F[i][0][1]=F[i][0][2]=M[i][0][0]=M[i][0][1]=M[i][0][2]=0; F[i][1][0]+=binom(g,1-p0); M[i][1][0]+=binom(nbf-g,1-p0); } // newborns have lived through their first year
        if(y==py-1||y==py||y==py+50){ long t=0; for(int i=0;i<V;i++)for(int a=0;a<AM;a++)for(int q=0;q<3;q++)t+=F[i][a][q]+M[i][a][q]; if(y==py-1)preplague=t; if(y==py)postplague=t; if(y==py+50)at50=t; }
      }
      for(int i=0;i<V;i++){int k=0;for(int a=0;a<AM;a++)for(int q=0;q<3;q++)k+=F[i][a][q]+M[i][a][q];N[i]=k;} free(mm);free(wm);
    } else { // A: one number per village; growth r(x), fitted outside and read from file rx.txt (x, r)
      static double xs[200],rs[200]; static int nx=0; if(!nx){FILE*f=fopen("rx.txt","r");while(fscanf(f,"%lf %lf",xs+nx,rs+nx)==2)nx++;fclose(f);}
      double *n=malloc(V*sizeof(double)); for(int i=0;i<V;i++)n[i]=sz; int burn=120; double zb=0;
      for(int y=-burn;y<Y;y++){ double h=y<0?harvest(&zb):H[y]; double tot=0; for(int i=0;i<V;i++){ double x=n[i]/(cap[i]*h); int k=0; while(k<nx-2&&x>xs[k+1])k++; double r=rs[k]+(rs[k+1]-rs[k])*(x-xs[k])/(xs[k+1]-xs[k]); double m=n[i]*(1+r); double sdv=sqrt(0.075*n[i]); m+=sdv*gauss(); if(y==py)m*=1-psev; if(m<0)m=0; n[i]=m; tot+=m; } if(y>=0)pyears+=tot; if(y==py-1)preplague=tot; if(y==py)postplague=tot; if(y==py+50)at50=tot; }
      for(int i=0;i<V;i++)N[i]=(int)(n[i]+.5); free(n);
    }
    long T=0;int ext=0;double s2=0; for(int i=0;i<V;i++){T+=N[i];ext+=N[i]<5;} double mean=(double)T/V; for(int i=0;i<V;i++)s2+=(N[i]-mean)*(N[i]-mean);
    printf("%c,%d,%d,%d,%ld,%.3f,%.3f,%d,%d,%d,%d\n",model,V,sz,rep,T,mean,sqrt(s2/(V>1?V-1:1)),ext,preplague,postplague,at50);
    free(H);free(N);
  }
  fprintf(stderr,"%c V=%d size=%d: %.2f s, %.1f million person-years per second\n",model,V,sz,(double)(clock()-t0)/CLOCKS_PER_SEC,pyears/1e6/((double)(clock()-t0)/CLOCKS_PER_SEC));
}
