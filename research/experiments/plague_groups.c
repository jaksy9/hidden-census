// Plague spreading through a village: persons, households as units, or everyone mixed evenly (one group)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
static uint64_t s[4]; static inline uint64_t rl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static inline uint64_t nx(void){uint64_t r=rl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rl(s[3],45);return r;}
static void seed(uint64_t x){for(int i=0;i<4;i++){x+=0x9e3779b97f4a7c15ULL;uint64_t z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;s[i]=z^(z>>31);}}
static inline double U(void){return (nx()>>11)*(1.0/9007199254740992.0);}
static int bin(int n,double p){int k=0;if(p<=0)return 0;for(int i=0;i<n;i++)k+=U()<p;return k;}
int main(int c,char**v){ char m=v[1][0]; int N=atoi(v[2]); double hs=atof(v[3]),bh=atof(v[4]),bv=atof(v[5]),g=atof(v[6]); int R=atoi(v[7]); seed(atoll(v[8])); int seeds=c>9?atoi(v[9]):2;
 double A=0,A2=0,wh=0,nh=0,smin=0; clock_t t=clock();
 int *hh=malloc(N*4),*st=malloc(N*4),*S=malloc(N*4),*I=malloc(N*4),*Z=malloc(N*4);
 for(int r=0;r<R;r++){ int H=0,n=0; while(n<N){ int z=1; double L=exp(-(hs-1)),p=1;int k=0; do{k++;p*=U();}while(p>L); z=k; if(z>N-n)z=N-n; for(int j=0;j<z;j++)hh[n+j]=H; Z[H]=z; n+=z; H++; }
  int T=0; 
  if(m=='P'){ memset(st,0,N*4); for(int j=0;j<seeds;j++)st[(int)(U()*N)]=1; int nI=1; while(nI){ nI=0; memset(I,0,H*4); for(int i=0;i<N;i++)if(st[i]==1){nI++;I[hh[i]]++;} double f=bv*nI/N; for(int i=0;i<N;i++){ if(st[i]==0){ if(U()<1-exp(-f-bh*I[hh[i]]))st[i]=3; } else if(st[i]==1&&U()<g)st[i]=2; } for(int i=0;i<N;i++)if(st[i]==3)st[i]=1; }
   memset(S,0,H*4); for(int i=0;i<N;i++){T+=st[i]!=0;S[hh[i]]+=st[i]==0;} }
  else if(m=='H'){ for(int h=0;h<H;h++){S[h]=Z[h];I[h]=0;} for(int j=0;j<seeds;j++){int i=hh[(int)(U()*N)]; if(S[i]>0){S[i]--;I[i]++;}} int nI=1; while(nI){ nI=0; for(int h=0;h<H;h++)nI+=I[h]; double f=bv*nI/N; for(int h=0;h<H;h++){ int x=bin(S[h],1-exp(-f-bh*I[h])); int y=bin(I[h],g); S[h]-=x; I[h]+=x-y; } } for(int h=0;h<H;h++)T+=Z[h]-S[h]; }
  else { int s0=N-seeds,i0=seeds; while(i0){ int x=bin(s0,1-exp(-bv*i0/N)); int y=bin(i0,g); s0-=x;i0+=x-y; } T=N-s0; }
  double a=(double)T/N; A+=a;A2+=a*a; smin+=a<.1; if(m!='M')for(int h=0;h<H;h++)if(Z[h]>1){nh++;wh+=S[h]==0;} }
 A/=R; printf("%c,%d,%.2f,%.4f,%.4f,%.4f,%.4f,%.3f\n",m,N,hs,A,sqrt(A2/R-A*A),nh?wh/nh:0,smin/R,(double)(clock()-t)/CLOCKS_PER_SEC); }
