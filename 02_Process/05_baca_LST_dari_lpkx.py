# Membaca raster LST dari LST kbb.lpkx (arsip 7z berisi file geodatabase ArcGIS) tanpa ArcGIS.
# Kebutuhan: pip install py7zr numpy rasterio
# Format blok (hasil rekayasa balik): tiap baris tabel raster = satu blok 128x128, dikompres zlib,
# isinya double big-endian (data dulu, lalu bitmask 2048 byte bila ada). Kunci blok = (level, baris*256, kolom*256).
import struct, zlib, numpy as np, py7zr, rasterio
from rasterio.transform import from_bounds
with py7zr.SevenZipFile('LST_kbb.lpkx') as z: z.extractall('lst_x')
g='lst_x/commondata/myproject30.gdb/a0000000e'   # nama tabel bisa berbeda: ambil .gdbtable terbesar
b=open(g+'.gdbtable','rb').read(); x=open(g+'.gdbtablx','rb').read()
n=struct.unpack('<I',b[4:8])[0]
offs=[int.from_bytes(x[16+i*5:21+i*5],'little') for i in range(n)]
M=np.full((5*128,4*128),np.nan)
for o in offs:
    ln=struct.unpack('<I',b[o:o+4])[0]; rec=b[o+4:o+4+ln]
    lvl,a,c=[struct.unpack('<I',rec[j:j+4])[0] for j in (4,8,12)]
    if lvl: continue
    d=zlib.decompress(rec[rec.find(b'\x78\x9c'):])
    M[a//256*128:(a//256+1)*128, c//256*128:(c//256+1)*128]=np.frombuffer(d[:128*128*8],'>f8').reshape(128,128)
M[(M<20)|(M>60)]=np.nan; M=M[:548,:422].astype('float32')
# Batas dari iteminfo.xml (extent lapisan)
t=from_bounds(107.4353638772,-6.93786860231188,107.54909059217,-6.7899160750174,422,548)
with rasterio.open('lst_kbb_30m.tif','w',driver='GTiff',height=548,width=422,count=1,dtype='float32',crs='EPSG:4326',transform=t,nodata=-9999,compress='deflate') as d:
    d.write(np.where(np.isfinite(M),M,-9999).astype('float32'),1)
