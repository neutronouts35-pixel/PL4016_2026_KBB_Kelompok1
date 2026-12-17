# PL4016_2026_KBB_Kelompok1

Peningkatan Akses Pejalan Kaki di Koridor Perkotaan Kabupaten Bandung Barat (Padalarang, Ngamprah, Batujajar).
Mata kuliah PL4016 Analitika dan Informatika Perkotaan, Program Studi Perencanaan Wilayah dan Kota, SAPPK ITB. Hasil sementara untuk UAS, 18 Desember 2026.

Situs: https://neutronouts35-pixel.github.io/PL4016_2026_KBB_Kelompok1/

## Struktur
| Folder | Isi |
|---|---|
| 01_Data | data hasil olahan (grid gabungan, Mapillary, GVI, missing link) dan KAMUS_DATA.md |
| 02_Process | notebook Colab, kode GVI, skrip tabel grid, template parameter MCDA |
| 03_Output | grafik dan lembar cek manual foto |
| 04_Report | laporan teknis |
| 05_Presentation | berkas presentasi |

## Cara mengulang analisis
1. Ekstrak batas wilayah studi (`01_Data/deliniasi_wilayah_studi.geojson`).
2. Buat token Mapillary (scope read), simpan di Colab Secrets dengan nama `MAPILLARY_TOKEN`. Jangan memasukkan token ke repositori.
3. Jalankan `02_Process/01_Cek_Mapillary_KBB.ipynb` (cakupan foto per sel dan per ruas jalan).
4. Tempel sel dari `02_GVI_putaran1_sel_A_B_C.txt` lalu `03_GVI_putaran2_sel_A2_sampai_G.txt` pada notebook yang sama, berurutan, tanpa restart runtime.
5. Jalankan `02_Process/04_build_grid_gabungan.py` untuk menyusun `grid_gabungan` (butuh layer grid dan isochrone dari `Walkability.lpkx`).

## Yang perlu dilengkapi tim
- [ ] `02_Process/MCDA_parameter_TEMPLATE.md`: definisi indeks, bobot beserta dasarnya, batas kelas, parameter isochrone (ganti nama menjadi `MCDA_parameter.md`).
- [ ] Hasil verifikasi manual foto: `03_Output/cek_manual/cek_manual_lokal_242foto.csv` (isi tiga kolom kosong).
- [ ] Laporan ke `04_Report`, presentasi ke `05_Presentation`.

## Penggunaan AI
Claude (Anthropic) dipakai untuk menulis kode pengambilan dan analisis data, menghitung kandidat missing link, menyusun tabel grid, dan membuat halaman situs. Verifikasi dan keputusan analitis oleh tim. Rincian di bagian "Pernyataan penggunaan AI" pada situs.

## Anggota
Faris Jundi Rabbani (15423093), Khaira Safina (15423102), Khansa Erlinda Yahya (15423103), Faqih Ahmad Zulfikar (15423105), Alissa Zikria (15423108).

## Atribusi dan lisensi data
OpenStreetMap contributors (ODbL), Mapillary (CC-BY-SA; foto tidak disertakan), batas administrasi BIG/TASWIL SRGI 2013.

## Catatan koreksi (18 Des 2026)
Data jalan OSM dipotong pada batas wilayah studi. Karena itu 74 dari 107 kandidat missing link dan 69 dari 86 komponen terputus (19,6 dari 20,5 km) menempel di batas dan belum pasti nyata. Klaim keterputusan hanya memakai bagian interior: 33 kandidat missing link dan 17 komponen (±0,9 km). Kolom grid: n_missing_link_interior, km_komponen_interior.

## Situs perjalanan
index.html = situs bernarasi (14 langkah, ada tebak-tebakan). laporan.html = lampiran data gaya laporan. Slot "Penjelasan SPI" dan tabel MCDA sengaja kosong untuk diisi anggota tim yang menjelaskan.

## Pembaruan 18 Des 2026
index.html dirombak menjadi cerita berpemandu (tokoh rekaan Rani), ditambah langkah kepadatan penduduk (SPI), LST, dan parameter MCDA dari laporan kelompok. Data baru: 01_Data/lst_kbb_30m.tif dan kolom lst_rata pada grid_gabungan.
