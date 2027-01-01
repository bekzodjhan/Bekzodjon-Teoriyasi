#include <bits/stdc++.h>
using namespace std; using clk=chrono::steady_clock;
static inline float bitsf(uint32_t u){float f;memcpy(&f,&u,4);return f;}
static inline uint32_t fbits(float f){uint32_t u;memcpy(&u,&f,4);return u;}
struct R{uint32_t n;uint8_t mode,k;uint32_t m;};
template<class F> double med(F f){vector<double>t;for(int r=0;r<9;r++){auto a=clk::now();f();t.push_back(chrono::duration<double,milli>(clk::now()-a).count());}sort(t.begin(),t.end());return t[4];}
int main(){
 const int N=10000000; mt19937 g(1); uniform_real_distribution<double>u(0,1);
 vector<float>x(N); vector<uint32_t>z(N); vector<R>rr(N); double pw[17],ip=1;for(int i=0;i<17;i++){pw[i]=ip;ip*=0.1;}
 for(int i=0;i<N;i++){double v=u(g);x[i]=v;bool s=v>0.5;float d=s?1-v:v;z[i]=(uint32_t)s<<31|fbits(d);
  double dd=1-v; if(dd>=0.1)rr[i]={0,0,0,(uint32_t)llround(v*1e6)};else{int k=(int)floor(-log10(dd));if(k<1)k=1;rr[i]={0,1,(uint8_t)k,(uint32_t)llround(dd*pow(10,k+1)*1e6)};}}
 volatile double sink; volatile size_t cnt;
 double a=med([&]{double s=0;for(float v:x)s+=v;sink=s;});
 double b=med([&]{double s=0;for(uint32_t c:z){double d=bitsf(c&0x7fffffff);s+=(c>>31)?1-d:d;}sink=s;});
 double c=med([&]{double s=0;for(auto&q:rr){s+=q.mode? 1-q.m*1e-6*pw[q.k+1] : q.m*1e-6;}sink=s;});
 double d=med([&]{size_t n=0;for(float v:x)n+=v<0.7f;cnt=n;});
 auto key=[](uint32_t c){uint32_t m=c&0x7fffffff;return (c>>31)?2u*0x3f000000u-m:m;};
 uint32_t th=key(1u<<31|fbits(0.3f));
 double e=med([&]{size_t n=0;for(uint32_t c2:z)n+=key(c2)<th;cnt=n;});
 // order check
 vector<pair<double,uint32_t>>o;for(int i=0;i<1000000;i++){double v=(i%2)?u(g):pow(10,-7*u(g));bool s=u(g)>0.5;float dm=v>0.5?1-v:v;uint32_t c3=(uint32_t)s<<31|fbits(dm);double val=s?1-(double)dm:dm;o.push_back({val,c3});}
 sort(o.begin(),o.end());long viol=0;for(size_t i=1;i<o.size();i++)viol+=key(o[i-1].second)>key(o[i].second);
 // neuron decay, 1e7 steps in float32
 float v1=1,v2=1;float dec=(float)exp(-1e-7),dk=(float)(-expm1(-1e-7));
 for(int i=0;i<N;i++){v1*=dec;v2-=v2*dk;} double v3=1;for(int i=0;i<N;i++)v3-=v3*(double)dk; printf("{\"v_bzt_double\":%.6f}\n",v3); double vd=1,q=exp(-1e-7);for(int i=0;i<N;i++)vd*=q;
 printf("{\"sum_f\":%g,\"sum_bzt32\":%g,\"sum_bztr\":%g,\"cmp_f\":%g,\"cmp_bzt\":%g,\"viol\":%ld,\"v_f32\":%.6f,\"v_bzt\":%.6f,\"v_true\":%.6f}\n",a,b,c,d,e,viol,v1,v2,vd);
}
