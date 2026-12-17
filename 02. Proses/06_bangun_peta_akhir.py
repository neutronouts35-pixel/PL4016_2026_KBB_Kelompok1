# Membangun data peta akhir: prioritas per heksagon, POI, zona dan titik intervensi, ruas 100 m prioritas sementara.
# Masukan: tiga lpkx tim (POI, kepadatan_hexa, Penentuan_prioritas) yang sudah diekstrak, grid_gabungan, jalan Mapillary, LST.
import os, warnings, json, numpy as np, pandas as pd, geopandas as gpd
from shapely.ops import linemerge, unary_union, substring
from shapely.geometry import Point, LineString
warnings.filterwarnings("ignore")
W='/home/claude/n3'; S='/home/claude/work4/site/01_Data'; O=W+'/out'
G=lambda n: os.path.abspath(f'{W}/{n}/commondata/myproject30.gdb')
p=gpd.read_file(G('Penentuan_prioritas'),layer='kepadatan_hexa_SpatialJoin'); p.crs=4326
z=gpd.read_file(G('Penentuan_prioritas'),layer='ZonalSt_kepadat1')
poi=gpd.read_file(G('POI'),layer='export_JSONToFe_PairwiseClip'); poi.crs=4326
bd=gpd.read_file(f'{S}/deliniasi_wilayah_studi.geojson').to_crs(4326)
hex_=p[['TARGET_FID','GRID_ID','SUM','Join_Count','Skor_Prioritas','geometry']].merge(z[['OBJECTID_1','MEAN']].rename(columns={'OBJECTID_1':'TARGET_FID','MEAN':'LST'}),on='TARGET_FID',how='left')
hex_=gpd.GeoDataFrame(hex_,crs=4326)
hex_['geometry']=hex_.geometry.force_2d() if hasattr(hex_.geometry,'force_2d') else hex_.geometry
hex_=hex_.rename(columns={'SUM':'penduduk','Join_Count':'poi_n','Skor_Prioritas':'skor','LST':'lst'})
# kelas (Natural Breaks 5 kelas dari tim): 4 | 5 | 6 | 7 | 8-9
hex_['kelas']=pd.cut(hex_.skor,[0,4,5,6,7,10],labels=['Sangat rendah','Rendah','Sedang','Tinggi','Sangat tinggi']).astype(str)
# kecamatan (titik tengah)
cen=hex_.copy(); cen['geometry']=hex_.geometry.centroid
k=gpd.sjoin(cen[['TARGET_FID','geometry']],bd[['NAMOBJ','geometry']],how='left',predicate='within').drop_duplicates('TARGET_FID')
hex_=hex_.merge(k[['TARGET_FID','NAMOBJ']].rename(columns={'NAMOBJ':'kecamatan'}),on='TARGET_FID',how='left')
# jangkauan 15 menit dari grid 2031 sel
gr=gpd.read_file(f'{S}/grid_gabungan.geojson'); gr.crs=4326
gc=gr.copy(); gc['geometry']=gr.geometry.centroid
j=gpd.sjoin(gc,hex_[['TARGET_FID','geometry']],predicate='within')
j['dat']=j.iso_datar_mnt.notna().astype(float); j['ler']=j.iso_lereng_mnt.notna().astype(float)
a=j.groupby('TARGET_FID').agg(jangkau_datar=('dat','mean'),jangkau_lereng=('ler','mean'),n_sel=('dat','size'),km_jalan=('km_jaringan_nontol','sum'),pejalan_pct=('persen_jalur_pejalan_eksplisit','mean'))
hex_=hex_.merge(a,on='TARGET_FID',how='left')
hex_[['jangkau_datar','jangkau_lereng']]=hex_[['jangkau_datar','jangkau_lereng']].fillna(0)
hex_['prioritas_utama']=(hex_.skor>=9)
hex_['kesenjangan']=(hex_.skor>=8)&(hex_.jangkau_lereng<0.25)   # prioritas tinggi dan jangkauan 15 menit (dengan lereng) rendah
# POI kategori
def kat(r):
    am,sh,hc,tu,hw,pt=[('' if pd.isna(r.get(c)) else str(r.get(c))) for c in ['amenity','shop','healthcare','tourism','highway','public_transport']]
    if pt in('station','platform') or hw=='bus_stop': return 'Transportasi'
    if hc or am in('pharmacy','clinic','doctors','dentist','hospital'): return 'Kesehatan'
    if am in('school','kindergarten','college','university'): return 'Pendidikan'
    if am=='place_of_worship': return 'Ibadah'
    if am in('restaurant','cafe','fast_food','food_court'): return 'Makan dan minum'
    if sh: return 'Toko'
    if am in('atm','bank'): return 'Bank dan ATM'
    if tu: return 'Wisata dan informasi'
    if am in('bench','waste_basket','toilets','parking_entrance'): return 'Fasilitas jalan'
    return 'Lainnya'
poi['kategori']=poi.apply(kat,axis=1)
poi['nama']=poi['name'].fillna(poi['name_id']).fillna('')
poi=poi[['nama','kategori','geometry']].copy(); poi['geometry']=poi.geometry.force_2d()
poi_h=gpd.sjoin(poi,hex_[['GRID_ID','geometry']],how='left',predicate='within')
# zona intervensi: heksagon skor 9 (prioritas utama) dikelompokkan dengan KMeans berbobot penduduk (k=8)
from sklearn.cluster import KMeans
s9=hex_[hex_.skor>=9].copy(); s9u=s9.to_crs(32748); cxy=np.c_[s9u.geometry.centroid.x,s9u.geometry.centroid.y]
wgt=s9.penduduk.fillna(s9.penduduk.median()).values
km=KMeans(8,n_init=20,random_state=7).fit(cxy,sample_weight=wgt); s9u['zona']=km.labels_
rows=[]
for zid,gz in s9u.groupby('zona'):
    w_=gz.penduduk.fillna(0).values+1e-6; c=gz.geometry.centroid
    rows.append(dict(zona=zid,geometry=Point(np.average(c.x,weights=w_),np.average(c.y,weights=w_)),n_hex=len(gz),penduduk=gz.penduduk.sum(),skor_rata=gz.skor.mean(),lst_rata=gz.lst.mean(),poi_n=int(gz.poi_n.sum()),luas_ha=len(gz)*10.04))
tit=gpd.GeoDataFrame(rows,crs=32748).sort_values('penduduk',ascending=False).reset_index(drop=True)
tit['id']=['Z%02d'%(i+1) for i in range(len(tit))]; tit['radius_m']=400
cz=gpd.sjoin(tit[['id','geometry']].to_crs(4326),bd[['NAMOBJ','geometry']],how='left',predicate='within').drop_duplicates('id')
tit=tit.merge(cz[['id','NAMOBJ']].rename(columns={'NAMOBJ':'kecamatan'}),on='id',how='left')
zon=s9u.dissolve(by='zona').reset_index().merge(tit[['zona','id']],on='zona')[['id','geometry']]
zon=zon.merge(tit.drop(columns='geometry'),on='id')
# ruas jalan 100 m
r=gpd.read_file(f'{S}/mapillary_cakupan_jalan.geojson').to_crs(32748)
r=r[~r.hw.isin(['motorway','motorway_link','trunk_link','footway','path','steps','track','corridor','pedestrian','cycleway'])]
r['key']=r.geometry.apply(lambda g:(tuple(np.round(g.coords[0],0)),tuple(np.round(g.coords[-1],0)))); r['key']=r.key.apply(lambda t:tuple(sorted(t)))
r=r.drop_duplicates('key')
hexu=hex_.to_crs(32748)
top=hexu[hexu.skor>=8]
Mr=np.load('/home/claude/lst/Mcrop.npy'); x0,x1,y0,y1=107.4353638772,107.54909059217,-6.93786860231188,-6.7899160750174; dx=(x1-x0)/422; dy=(y1-y0)/548
def lst_at(pt):
    q=gpd.GeoSeries([pt],crs=32748).to_crs(4326).iloc[0]; jj=int((q.x-x0)/dx); ii=int((y1-q.y)/dy)
    if 0<=ii<548 and 0<=jj<422:
        w=Mr[max(ii-1,0):ii+2,max(jj-1,0):jj+2]; return float(np.nanmean(w)) if np.isfinite(w).any() else np.nan
    return np.nan
poiu=poi.to_crs(32748); poi_idx=poiu.sindex
pieces=[]
for hw,gh in r.groupby('hw'):
    u=unary_union(list(gh.geometry))
    parts=list(u.geoms) if hasattr(u,'geoms') else [u]
    lines=[]
    for pt_ in parts:
        if pt_.geom_type=='LineString': lines.append(pt_)
        else:
            try:
                mg=linemerge(pt_); lines+= list(mg.geoms) if mg.geom_type=='MultiLineString' else [mg]
            except Exception: pass
    lines=[l for l in lines if l.geom_type=='LineString']
    mg=unary_union(lines); mg=linemerge(mg) if mg.geom_type=='MultiLineString' else mg
    lines=list(mg.geoms) if mg.geom_type=='MultiLineString' else [mg]
    for ln in lines:
        L=ln.length
        if L<50: continue
        n=int(np.floor(L/100)) or 1
        for i in range(n):
            a0=i*100 if n>1 else 0; b0=min(L,(i+1)*100) if n>1 else L
            seg=substring(ln,a0,b0)
            if seg.length<50: continue
            pieces.append((hw,seg))
seg=gpd.GeoDataFrame(pieces,columns=['hw','geometry'],crs=32748)
mid=seg.geometry.interpolate(.5,normalized=True); sm=gpd.GeoDataFrame(geometry=mid,crs=32748)
jh=gpd.sjoin(sm,top[['GRID_ID','skor','penduduk','geometry']],how='left',predicate='within')
jh=jh[~jh.index.duplicated()]
seg['skor_hex']=jh.skor.values; seg['grid_id']=jh.GRID_ID.values; seg['penduduk_hex']=jh.penduduk.values
seg=seg[seg.skor_hex.notna()].copy()
mid=seg.geometry.interpolate(.5,normalized=True)
seg['poi_100m']=[len(poi_idx.query(m.buffer(100),predicate='intersects')) for m in mid]
seg['lst']=[lst_at(m) for m in mid]
expo={'primary':1,'secondary':1,'trunk':1,'tertiary':.9,'unclassified':.5,'residential':.4,'service':.2,'living_street':.2}
seg['eksposur']=seg.hw.map(expo).fillna(.3)
seg['n_skor']=(seg.skor_hex-4)/5
seg['n_poi']=np.clip(seg.poi_100m,0,3)/3
seg['n_lst']=np.clip((seg.lst.fillna(seg.lst.median())-27)/(42-27),0,1)
seg['skor_ruas']=(100*(.4*seg.n_skor+.2*seg.n_poi+.2*seg.eksposur+.2*seg.n_lst)).round(1)
# peringkat dengan jarak minimal 300 m antar ruas terpilih
seg=seg.sort_values('skor_ruas',ascending=False).reset_index(drop=True)
chosen=[]
for i,rw in seg.iterrows():
    c=rw.geometry.centroid
    if all(c.distance(seg.geometry[k].centroid)>=300 for k in chosen): chosen.append(i)
    if len(chosen)==10: break
top10=seg.loc[chosen].copy(); top10['rank']=range(1,11)
kc=gpd.sjoin(top10[['rank','geometry']].to_crs(4326).assign(geometry=lambda d:d.geometry.centroid),bd[['NAMOBJ','geometry']],how='left',predicate='within').drop_duplicates('rank')
top10=top10.merge(kc[['rank','NAMOBJ']].rename(columns={'NAMOBJ':'kecamatan'}),on='rank')
def near_poi(g):
    d=poiu.distance(g.centroid); i=d.idxmin(); return (poiu.nama[i] or poiu.kategori[i], round(float(d[i])))
npoi=top10.geometry.apply(near_poi); top10['poi_terdekat']=[a for a,b in npoi]; top10['jarak_poi_m']=[b for a,b in npoi]
cand=seg.head(300)
# tulis
def w(df,name,cols=None):
    d=df.to_crs(4326) if df.crs and df.crs.to_epsg()!=4326 else df
    if cols: d=d[cols+['geometry']]
    d.to_file(f'{O}/{name}.geojson',driver='GeoJSON')
hex_out=hex_.drop(columns=['TARGET_FID']).copy()
for c in ['penduduk','lst','jangkau_datar','jangkau_lereng','km_jalan','pejalan_pct']: hex_out[c]=hex_out[c].round(3)
hex_out.to_file(f'{O}/hex_prioritas.geojson',driver='GeoJSON')
w(poi_h.drop(columns=['index_right']).rename(columns={'GRID_ID':'grid_id'}),'poi_fasilitas')
w(tit,'titik_intervensi',['id','kecamatan','n_hex','penduduk','skor_rata','lst_rata','poi_n','luas_ha','radius_m'])
w(zon,'zona_intervensi',['id','n_hex','penduduk','skor_rata','lst_rata','luas_ha'])
w(top10,'ruas_prioritas_top10',['rank','hw','kecamatan','grid_id','skor_hex','poi_100m','lst','skor_ruas','poi_terdekat','jarak_poi_m'])
w(cand,'ruas_kandidat_300',['hw','grid_id','skor_hex','poi_100m','lst','skor_ruas'])
hex_out.drop(columns='geometry').to_csv(f'{O}/hex_prioritas.csv',index=False)
top10.drop(columns='geometry').to_csv(f'{O}/ruas_prioritas_top10.csv',index=False)
tit.drop(columns='geometry').to_csv(f'{O}/titik_intervensi.csv',index=False)
print(hex_out.kelas.value_counts().to_dict()); print(tit.drop(columns='geometry').round(2).to_string()); print(top10.drop(columns='geometry').round(2).to_string())
print('kesenjangan hex',int(hex_.kesenjangan.sum()),'utama',int(hex_.prioritas_utama.sum()))
