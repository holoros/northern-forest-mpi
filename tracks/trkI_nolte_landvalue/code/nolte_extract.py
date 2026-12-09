## Extract Nolte (2020, PNAS) PLACES fair market value (places_fmv_all, places_fmv_vacant; 480 m, EPSG:5070) at PUBLIC (fuzzed) plot positions of the harvest pairs. Coordinates are read, used and discarded; only raster values are written.
import csv, numpy as np, rasterio
from osgeo import osr
raw="/tmp/garcia_ns_raw"; D="/home/aaron/jobs/harvest_ns_20261207"; O="/home/aaron/jobs/nolte_join_20261209"
pairs=list(csv.DictReader(open(f"{D}/data/harvest_pairs.csv"))); geo={}
for s in ["ME","NH","VT","MN","WI","MI"]:
    for r in csv.DictReader(open(f"{raw}/{s}_PLOTGEOM.csv")): geo[r["CN"]]=(r["LAT"],r["LON"])
res={}
for nm in ["all","vacant"]:
    src=rasterio.open(f"{D}/layers/nolte/1 estimates/places_fmv_{nm}.tif"); a=src.read(1)
    s4=osr.SpatialReference(); s4.ImportFromEPSG(4269); s5=osr.SpatialReference(); s5.ImportFromWkt(src.crs.to_wkt())
    s4.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER); s5.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    ct=osr.CoordinateTransformation(s4,s5); out=[]
    for p in pairs:
        g=geo.get(p["PREV_PLT_CN"]); v=float("nan")
        if g and g[0] and g[1]:
            x,y,_=ct.TransformPoint(float(g[1]),float(g[0]))
            try:
                r,c=src.index(x,y)
                if 0<=r<a.shape[0] and 0<=c<a.shape[1]: v=float(a[r,c])
            except Exception: pass
            if v==src.nodata: v=float("nan")
        out.append(v)
    res[nm]=out; print(nm,"valid",int(np.isfinite(out).sum()),"of",len(out),"quantiles",np.nanpercentile(out,[1,25,50,75,99]).round(3))
with open(f"{O}/nolte_at_pairs.csv","w") as f:
    f.write("PLT_CN2,fmv_all,fmv_vacant\n")
    for p,a_,v_ in zip(pairs,res["all"],res["vacant"]): f.write(f"{p['PLT_CN2']},{a_},{v_}\n")
