# Paket data tim PL4016, Kelompok 1 (Padalarang, Ngamprah, Batujajar)

Dibuat 17 Des 2026. Semua file memakai WGS84 (EPSG:4326) kecuali dinyatakan lain. Panjang dan luas dihitung di UTM 48S (EPSG:32748).

## File utama: grid_gabungan.geojson dan grid_gabungan.csv
Satu baris per sel heksagon (2.031 sel, GRID_ID sama dengan layer grid di Walkability.lpkx). Isi GeoJSON sama dengan CSV, ditambah poligon.

| Kolom | Arti | Sumber |
|---|---|---|
| GRID_ID | id sel heksagon | grid kelompok |
| luas_m2 | luas sel (m2) | dihitung |
| iso_datar_mnt | menit tempuh terkecil (5/10/15) yang menutupi titik tengah sel, isochrone datar. Kosong = di luar 15 menit | Isochrone_Datar |
| iso_lereng_mnt | sama, isochrone dengan lereng | Isochrone_Lereng |
| km_jalan_lain | panjang jalan OSM non-tol dan non-jalur-pejalan (km) | OSM roads |
| km_pejalan_eksplisit | panjang footway, path, pedestrian, steps di OSM (km) | OSM roads |
| km_tol | panjang jalan tol (km) | OSM roads |
| km_jaringan_nontol | km_jalan_lain + km_pejalan_eksplisit | dihitung |
| persen_jalur_pejalan_eksplisit | km_pejalan_eksplisit / km_jaringan_nontol (%) | dihitung |
| kerapatan_jalan_km_km2 | km_jaringan_nontol per km2 | dihitung |
| n_titik_transportasi | jumlah titik transportasi OSM di dalam sel | OSM transport |
| n_kandidat_missing_link | jumlah kandidat missing link (celah 1 sampai 40 m), TERMASUK yang menempel di batas wilayah (kemungkinan artefak pemotongan) | dihitung, lihat bawah |
| n_missing_link_interior | sama, tetapi hanya yang berjarak ≥50 m dari batas wilayah (lebih dapat dipercaya) | dihitung |
| km_komponen_terputus | panjang komponen terpisah dari jaringan utama (km), TERMASUK yang menyentuh batas wilayah | dihitung, lihat bawah |
| km_komponen_interior | sama, hanya komponen yang tidak menyentuh batas wilayah (<30 m) | dihitung |
| cakupan_mapillary_persen | persen panjang jalan non-tol yang tertutup foto Mapillary (ruas dibobot panjang). Kosong = sel tanpa jalan | Mapillary API v4 |
| jalan_tercakup_80_persen | persen panjang jalan yang cakupannya >= 80% | Mapillary API v4 |
| n_foto_gvi | jumlah foto Mapillary yang dianalisis GVI dan jatuh di sel ini (non-tol) | gvi_gabungan.csv |
| gvi_rata | rata-rata GVI foto di sel (kosong bila n_foto_gvi = 0). Hanya 167 dari 2.031 sel punya nilai | gvi_gabungan.csv |
| dalam_wilayah_studi | titik tengah sel berada di dalam batas 3 kecamatan | deliniasi |
| lst_rata | rata-rata suhu permukaan tanah (°C) pada jendela 5 × 5 piksel (±150 m) di titik tengah sel. Kosong pada 11 sel di luar cakupan raster | lst_kbb_30m.tif |
| lon, lat | titik tengah sel | dihitung |

## File pendukung
- deliniasi_wilayah_studi.geojson: batas Ngamprah, Padalarang, Batujajar (sumber BIG/TASWIL SRGI 2013, dari deliniasi.lpkx), luas sekitar 116,6 km2.
- kandidat_missing_links_osm.geojson: 107 garis penghubung kandidat, 74 di antaranya berjarak <50 m dari batas wilayah (kolom dekat_batas = true) dan kemungkinan artefak pemotongan data OSM pada batas; 33 berada di dalam wilayah. Metode: jalan tol dikeluarkan, semua titik vertex dibulatkan 1 m sebagai simpul, komponen graf dihitung dengan networkx, ujung buntu dicocokkan ke simpul komponen lain dalam radius sekitar 30 m. INI KANDIDAT dari data OSM, belum diverifikasi lapangan.
- komponen_terputus_osm.geojson: 86 komponen jaringan yang tidak tersambung ke jaringan utama (sekitar 20,5 km). 69 komponen (19,6 km) menyentuh batas wilayah (komp_dekat_batas = true), jadi belum pasti benar-benar terputus karena sambungannya mungkin ada di luar wilayah yang dipotong. Hanya 17 komponen (0,9 km) berada di dalam wilayah.
- mapillary_cakupan_jalan.geojson: cakupan foto per ruas jalan (hw = kelas jalan OSM, len_m, cov_share 0 sampai 1). Hitungan awal dari osmnx berarah, jadi jalan dua arah muncul dua kali, persentase tidak terpengaruh.
- mapillary_cakupan_grid.geojson: cakupan foto pada grid persegi 250 m (n_all, n_recent sejak 2020).
- fig_*.png: grafik dari cek cakupan Mapillary.

## Yang BELUM ada di paket ini
- SPI, bobot MCDA, batas kelas, deficit index, prioritas ruas 100 m.
- Penduduk (WorldPop, GHSL, BPS), lereng/DEM, NDVI.

## LST
- lst_kbb_30m.tif: raster suhu permukaan (°C), WGS84, 422 × 548 piksel (±30 m), nodata -9999. Dibaca dari LST kbb.lpkx milik anggota tim (nama lapisan LST_Ngamprah_Batujajar__Clip). Statistik raster cocok dengan metadata ArcGIS (min 26,13, maks 51,66, rata-rata 33,95). Tanggal citra dan sensor belum tercatat di berkas, tanyakan ke pembuatnya sebelum dikutip. Raster tidak mencakup sekitar 0,6 km paling utara wilayah studi.

## Berkas GVI
- gvi_gabungan.csv/.geojson: 546 foto (364 arteri, 182 jalan lokal) setelah foto dalam 40 m dari jalan tol dibuang. Kolom: id foto, hw (kelas jalan OSM), year, lon, lat, gvi (proporsi piksel vegetasi), gvi_plus_terrain, trotoar (proporsi piksel berlabel sidewalk oleh model, BUKAN bukti trotoar ada), jalan, langit, kelompok.
- gvi_putaran1_acak_500.csv dan gvi_putaran2_jalan_lokal_114.csv: keluaran mentah dua putaran sebelum penyaringan tol.
- Foto tidak disertakan (lisensi CC-BY-SA dan ukuran). Gunakan kolom id: https://www.mapillary.com/app/?pKey=ID

## Catatan kehati-hatian
0. Data jalan OSM yang dipakai sudah dipotong (clip) pada batas wilayah studi. Ruas yang terpotong terlihat seperti komponen terpisah atau celah di batas. Karena itu gunakan kolom *_interior untuk klaim tentang keterputusan, dan anggap yang menempel batas sebagai belum pasti. Penyelesaian penuh membutuhkan data OSM dengan penyangga (buffer) di luar batas.
1. Jalur pejalan eksplisit OSM hanya sekitar 4,6% jaringan. Itu mencerminkan pemetaan OSM yang tipis, bukan bukti tidak ada trotoar.
2. Cakupan Mapillary rendah (sekitar 21% jalan, 2022 mendominasi) dan condong ke jalan arteri. Jangan dipakai sebagai ukuran kualitas jalan tanpa penyesuaian.
3. Konektivitas di sini murni topologi jaringan. Itu tidak membuktikan trotoar ada.
4. Kecepatan jalan, fungsi lereng, dan titik asal isochrone belum dikonfirmasi. Sel isochrone dihitung dari titik tengah sel, jadi sel yang sebagian saja tertutup bisa tidak terhitung.
5. Luas sel sekitar 62.800 m2 (sisi heksagon sekitar 155 m), setara kotak 250 x 250 m (62.500 m2). Tulis 'heksagon seluas kotak 250 m' agar konsisten dengan laporan.
7. LST adalah satu citra dan mengukur suhu permukaan, bukan suhu yang dirasakan orang. Korelasi dengan variabel lain bukan bukti sebab-akibat.
6. Atribusi: OpenStreetMap contributors (ODbL), Mapillary (CC-BY-SA, foto tidak disertakan, hanya ID).
