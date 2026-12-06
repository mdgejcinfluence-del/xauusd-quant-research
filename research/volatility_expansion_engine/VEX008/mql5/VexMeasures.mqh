// VEX v1 - Mesures mathematiques (portage de vex/measures.py, formules VEX-005)
// Convention: valeurs invalides = EMPTY_VALUE explicite, jamais d'exception silencieuse.
double VexRealizedVol(const double &rets[], int t, int w)
{
   if(t-w+1 < 0) return EMPTY_VALUE;
   double s=0.0;
   for(int i=t-w+1;i<=t;i++){ if(rets[i]==EMPTY_VALUE) return EMPTY_VALUE; s+=rets[i]*rets[i]; }
   return MathSqrt(s)*10000.0;
}
double VexBipowerVol(const double &rets[], int t, int w)
{
   if(t-w < 0) return EMPTY_VALUE;
   double s=0.0;
   for(int i=t-w+1;i<=t;i++){
      if(rets[i]==EMPTY_VALUE || rets[i-1]==EMPTY_VALUE) return EMPTY_VALUE;
      s+=MathAbs(rets[i])*MathAbs(rets[i-1]);
   }
   return MathSqrt((M_PI/2.0)*( (double)w/(w-1) )*s)*10000.0;
}
double VexJumpShare(double rv, double bv)
{
   if(rv==EMPTY_VALUE || bv==EMPTY_VALUE || rv<=0.0) return EMPTY_VALUE;
   double js=(rv*rv-bv*bv)/(rv*rv);
   return (js>0.0? js : 0.0);
}
string VexJumpClass(double js, double max_share)
{
   if(js==EMPTY_VALUE) return "UNKNOWN_JUMP";
   return (js>max_share)? "JUMP_DOMINANT" : "GRADUAL";
}
double VexMedian(double &vals[], int n)
{
   if(n<=0) return EMPTY_VALUE;
   double tmp[]; ArrayResize(tmp,n);
   for(int i=0;i<n;i++) tmp[i]=vals[i];
   ArraySort(tmp);
   if(n%2==1) return tmp[n/2];
   return 0.5*(tmp[n/2-1]+tmp[n/2]);
}
