# Menyusun tabel grid gabungan (grid_gabungan.csv/.geojson) dari layer kelompok + hasil Mapillary + missing links.
# Perlu: geopandas, pandas, numpy. Jalankan dari folder repositori.
import geopandas as gpd, pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
G='PATH/KE/myproject30.gdb'  # hasil ekstrak Walkability.lpkx (7-zip), ganti path ini; rd=lambda n: gpd.read_file(G,layer=n)
hex_=rd('GenerateTessella_SpatialJoin')[['GRID_ID','geometry']].copy()
dat=rd('Isochrone_Datar'); ler=rd('Isochrone_Lereng')
roads=rd('gis_osm_roads_free_1_Clip'); trans=rd('gis_osm_transport_free__Clip')
mp='01_Data/mapillary_cakupan_jalan.geojson'
cov=gpd.read_file(mp).to_crs(32748)
ml=gpd.read_file('01_Data/kandidat_missing_links_osm.geojson').to_crs(32748)
kt=gpd.read_file('01_Data/komponen_terputus_osm.geojson').to_crs(32748)
bound=gpd.read_file('01_Data/deliniasi_wilayah_studi.geojson').to_crs(32748)
hex_['luas_m2']=hex_.area.round(0)
cen=hex_.copy(); cen['geometry']=hex_.centroid

# isochrone: menit terkecil yang menutupi centroid sel
def iso(iso_gdf, nama):
    j=gpd.sjoin(cen[['GRID_ID','geometry']], iso_gdf[['ToBreak','geometry']].to_crs(32748), how='left', predicate='within')
    m=j.groupby('GRID_ID').ToBreak.min()
    return hex_.GRID_ID.map(m).rename(nama)
hex_['iso_datar_mnt']=iso(dat,'iso_datar_mnt').values
hex_['iso_lereng_mnt']=iso(ler,'iso_lereng_mnt').values

# jalan OSM per sel
roads=roads.to_crs(32748)
roads['kelas']=np.where(roads.fclass.isin(['motorway','motorway_link']),'tol',
              np.where(roads.fclass.isin(['footway','path','pedestrian','steps']),'pejalan_eksplisit','jalan_lain'))
pieces=gpd.overlay(roads[['kelas','geometry']], hex_[['GRID_ID','geometry']], how='intersection', keep_geom_type=True)
pieces['len']=pieces.length
t=pieces.pivot_table(index='GRID_ID',columns='kelas',values='len',aggfunc='sum',fill_value=0)
for c in ['tol','pejalan_eksplisit','jalan_lain']:
    if c not in t: t[c]=0
hex_=hex_.merge((t/1000).round(3).rename(columns={'tol':'km_tol','pejalan_eksplisit':'km_pejalan_eksplisit','jalan_lain':'km_jalan_lain'}),left_on='GRID_ID',right_index=True,how='left')
for c in ['km_tol','km_pejalan_eksplisit','km_jalan_lain']: hex_[c]=hex_[c].fillna(0)
hex_['km_jaringan_nontol']=(hex_.km_pejalan_eksplisit+hex_.km_jalan_lain).round(3)
hex_['persen_jalur_pejalan_eksplisit']=np.where(hex_.km_jaringan_nontol>0,(100*hex_.km_pejalan_eksplisit/hex_.km_jaringan_nontol).round(1),np.nan)
hex_['kerapatan_jalan_km_km2']=(hex_.km_jaringan_nontol/(hex_.luas_m2/1e6)).round(1)

# titik transportasi
j=gpd.sjoin(trans.to_crs(32748)[['geometry']],hex_[['GRID_ID','geometry']],predicate='within')
hex_['n_titik_transportasi']=hex_.GRID_ID.map(j.groupby('GRID_ID').size()).fillna(0).astype(int)

# missing links (titik tengah) dan komponen terputus (panjang)
mm=ml.copy(); mm['geometry']=ml.interpolate(0.5,normalized=True)
j=gpd.sjoin(mm[['geometry']],hex_[['GRID_ID','geometry']],predicate='within')
hex_['n_kandidat_missing_link']=hex_.GRID_ID.map(j.groupby('GRID_ID').size()).fillna(0).astype(int)
kp=gpd.overlay(kt[['geometry']],hex_[['GRID_ID','geometry']],how='intersection',keep_geom_type=True); kp['len']=kp.length
hex_['km_komponen_terputus']=(hex_.GRID_ID.map(kp.groupby('GRID_ID').len.sum()).fillna(0)/1000).round(3)

# cakupan Mapillary berbobot panjang (tanpa tol)
cov=cov[~cov.hw.isin(['motorway','motorway_link'])]
cp=gpd.overlay(cov[['cov_share','geometry']],hex_[['GRID_ID','geometry']],how='intersection',keep_geom_type=True); cp['len']=cp.length
cp['cv']=cp.cov_share*cp.len; cp['hi']=np.where(cp.cov_share>=0.8,cp.len,0)
a=cp.groupby('GRID_ID')[['len','cv','hi']].sum()
hex_['cakupan_mapillary_persen']=(100*hex_.GRID_ID.map(a.cv/a.len)).round(1)
hex_['jalan_tercakup_80_persen']=(100*hex_.GRID_ID.map(a.hi/a.len)).round(1)

# di dalam wilayah studi?
hex_['dalam_wilayah_studi']=hex_.geometry.centroid.within(bound.unary_union)
ll=hex_.copy(); c=ll.geometry.centroid.to_crs(4326); hex_['lon']=c.x.round(5); hex_['lat']=c.y.round(5)
out=hex_.to_crs(4326)
out.to_file('grid_gabungan.geojson',driver='GeoJSON')
pd.DataFrame(out.drop(columns='geometry')).to_csv('grid_gabungan.csv',index=False)
d=pd.DataFrame(out.drop(columns='geometry'))
print(d.describe().T[['count','mean','min','max']].round(2).to_string())
print(d.dalam_wilayah_studi.value_counts().to_dict())
print(d.iso_datar_mnt.value_counts(dropna=False).to_dict(), d.iso_lereng_mnt.value_counts(dropna=False).to_dict())
