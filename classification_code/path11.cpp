// Adapted from the archived repeated-CV solver for the current C grid and outer refits.
#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
constexpr int D=20;
// Update the normal equations only when a row enters or leaves the squared-hinge active set.
extern "C" __declspec(dllexport) int path(int n,int d,int k,double* X,int* y,double* init,double* out,double* mult,int only){
 double cs[]={.0001,.0005,.001,.005,.01,.05,.1,.5,1.,5.,10.};
 vector<double> Z(n*d),pred(n),delta(n),label(n);
 vector<unsigned char> active(n);
 for(int j=0;j<d;j++) for(int i=0;i<n;i++) Z[j*n+i]=X[i*d+j];
 auto dot=[&](double* v,double* z){
  fill(z,z+n,0.);
  for(int j=0;j<d;j++){
   double* a=Z.data()+j*n;
   #pragma GCC ivdep
   for(int i=0;i<n;i++) z[i]+=v[j]*a[i];
  }
 };
 for(int cls=0;cls<(k==2?1:k);cls++){
  double w[D]={},G[D][D]={},b[D]={};
  for(int i=0;i<n;i++) label[i]=y[i]==(k==2?1:cls)?1.:-1.;
  for(int j=0;j<d;j++){
   for(int h=0;h<=j;h++)G[j][h]=init[j*d+h];
   for(int i=0;i<n;i++) b[j]+=Z[j*n+i]*label[i]*mult[i];
  }
  fill(active.begin(),active.end(),1);
  fill(pred.begin(),pred.end(),0.);
  for(double c:cs){
   if(only>=0 && c!=cs[only])continue;
   double reg=.5/c;
   for(int iter=0;;iter++){
    if(iter>=180)return 1;
    for(int i=0;i<n;i++){
     bool on=label[i]*pred[i]<mult[i];
     if(on==active[i])continue;
     active[i]=on;
     double* x=X+i*d;
     for(int j=0;j<d;j++){
      double u=on?x[j]:-x[j];
      b[j]+=u*label[i]*mult[i];
      for(int h=0;h<=j;h++)G[j][h]+=u*x[h];
     }
    }
    double L[D][D],v[D],step[D],err=0,sl=0,ss=0;
    for(int j=0;j<d;j++){
     for(int h=0;h<=j;h++){
      double u=G[j][h]+(j==h?reg:0);
      for(int l=0;l<h;l++)u-=L[j][l]*L[h][l];
      L[j][h]=j==h?sqrt(u):u/L[h][h];
     }
     double u=b[j];
     for(int h=0;h<j;h++)u-=L[j][h]*v[h];
     v[j]=u/L[j][j];
    }
    for(int j=d-1;j>=0;j--){
     double u=v[j];
     for(int h=j+1;h<d;h++)u-=L[h][j]*v[h];
     v[j]=u/L[j][j];
     step[j]=v[j]-w[j];ss+=step[j]*step[j];sl+=w[j]*step[j];
    }
    if(!isfinite(ss))return 2;
    if(ss<1e-20)break;
    dot(step,delta.data());
    double t=1;
    for(int i=0;i<n;i++){
     double u=max(0.,mult[i]-label[i]*pred[i]);err+=u*u;
    }
    while(t>1e-9){
     double loss=reg*t*(2*sl+t*ss);
     for(int i=0;i<n;i++){
      double u=max(0.,mult[i]-label[i]*(pred[i]+t*delta[i]));loss+=u*u;
     }
     if(loss<=err+1e-10*(1+err))break;
     t*=.5;
    }
    for(int j=0;j<d;j++)w[j]+=t*step[j];
    for(int i=0;i<n;i++)pred[i]+=t*delta[i];
   }
   for(int j=0;j<d;j++)*out++=w[j];
  }
 }
 return 0;
}
