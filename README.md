# PL4016_2026_KBB_Kelompok1

Peningkatan Akses Pejalan Kaki di Koridor Perkotaan Kabupaten Bandung Barat (Padalarang, Ngamprah, Batujajar). PL4016 Analitika dan Informatika Perkotaan, PWK SAPPK ITB. Hasil sementara untuk UAS 18 Desember 2026, perlu survei lapangan.

Situs: https://neutronouts35-pixel.github.io/PL4016_2026_KBB_Kelompok1/

## Folder pengumpulan
| Folder | Isi |
|---|---|
| `01. Data` | semua data olahan: grid, penduduk dan prioritas, POI, zona dan titik intervensi, 10 ruas, LST (GeoTIFF), jaringan, Mapillary, GVI, KAMUS_DATA.md |
| `02. Proses` | notebook Colab, kode GVI, skrip grid, pembaca LST, `06_bangun_peta_akhir.py`, template MCDA |
| `03. Output` | `Peta/` (gambar peta), `Grafik/`, `Laporan/` (laporan akhir .docx dan .pdf) |

`index.html`, `laporan.html`, `assets/` dan `01_Data/` adalah berkas situs. `01_Data/` sama isinya dengan `01. Data` (nama tanpa spasi dipakai situs karena alamat web).

## Mengulang analisis
1. Batas wilayah: `01. Data/deliniasi_wilayah_studi.geojson`.
2. Token Mapillary (scope read) hanya di Colab Secrets bernama `MAPILLARY_TOKEN`. Jangan masukkan ke repositori. Hapus aplikasi developer Mapillary setelah selesai.
3. `02. Proses/01_Cek_Mapillary_KBB.ipynb`, lalu tempel sel GVI putaran 1 dan 2 tanpa restart runtime.
4. `04_build_grid_gabungan.py` untuk grid gabungan, `05_baca_LST_dari_lpkx.py` untuk raster LST, `06_bangun_peta_akhir.py` untuk zona, titik, dan ruas prioritas (butuh lapisan dari POI.lpkx, kepadatan_hexa.lpkx, Penentuan_prioritas.lpkx).

## Yang perlu dilengkapi tim
- [ ] Rumus Skor_Prioritas (Lampiran D laporan) dan `02. Proses/MCDA_parameter_TEMPLATE.md`.
- [ ] Ekspor peta SPI dan kepadatan beresolusi tinggi dari ArcGIS ke `assets/img/peta_spi.jpg` dan `peta_sum.jpg` (sekarang beresolusi rendah).
- [ ] Verifikasi manual foto: `03. Output/Grafik/cek_manual/`.
- [ ] Cek pernyataan penggunaan AI terhadap KAK butir 2.8.

## Penggunaan AI
Claude (Anthropic) dipakai untuk kode pengambilan dan analisis data, penyusunan grid, situs, dan draf laporan. Verifikasi dan keputusan analitis oleh tim.

## Anggota
Faris Jundi Rabbani (15423093), Khaira Safina (15423102), Khansa Erlinda Yahya (15423103), Faqih Ahmad Zulfikar (15423105), Alissa Zikria (15423108).

## Atribusi
OpenStreetMap contributors (ODbL), Mapillary (CC BY-SA 4.0; foto tidak disertakan), batas BIG/TASWIL SRGI 2013, peta dasar CARTO.

## Catatan koreksi
Jalan OSM terpotong di batas wilayah: 74 dari 107 kandidat missing link dan 69 dari 86 komponen terputus menempel di batas. Klaim hanya memakai bagian interior (33 tautan, 17 komponen ±0,9 km).
