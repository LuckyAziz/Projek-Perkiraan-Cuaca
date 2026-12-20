# LAPORAN PROYEK MATA KULIAH KECERDASAN BUATAN
## Evaluasi dan Prediksi Cuaca Jangka Pendek Wilayah Jebres, Pucangsawit, dan Mojosongo, Kota Surakarta: Perbandingan Model *Machine Learning* terhadap Prakiraan Resmi BMKG

**Disusun oleh:**
1. Lucky Aziz Putra Pratama — I0724029 
2. Dustin Budi Sunjoyo — I0724041
3. Julian Fikri Rahmat Fajri — I0724028 

**Program Studi Teknik Elektro**  
**Universitas Sebelas Maret, Surakarta**  
**2026**

---

## BAB 1. PENDAHULUAN

### 1.1 Latar Belakang
Informasi cuaca jangka pendek memiliki peranan penting dalam menunjang aktivitas harian masyarakat, perencanaan kegiatan luar ruang, hingga pengambilan keputusan operasional di kawasan perkotaan seperti Kecamatan Jebres, Kota Surakarta. Saat ini, rujukan utama prakiraan cuaca di Indonesia disediakan oleh Badan Meteorologi, Klimatologi, dan Geofisika (BMKG) melalui layanan Data Terbuka.

Di sisi lain, perkembangan algoritma *machine learning* dan ketersediaan data historis cuaca terbuka memungkinkan pengembangan model prediksi berbasis data (*data-driven*) yang dilatih secara spesifik pada karakteristik iklim lokal. Oleh karena itu, penting untuk melakukan evaluasi objektif guna mengetahui sejauh mana model *machine learning* lokal dapat menyamai atau mengungguli tingkat akurasi prakiraan cuaca resmi BMKG pada skala kelurahan.

### 1.2 Rumusan Masalah
1. Bagaimana membangun sistem akuisisi data prakiraan cuaca BMKG dan data historis pembanding secara otomatis dan berkelanjutan untuk wilayah Jebres?
2. Bagaimana performa model *machine learning* (**Random Forest**) dibandingkan dengan metode *baseline* statistik (**Persistensi** dan **Klimatologi**) pada data historis?
3. Bagaimana perbandingan akurasi prediksi suhu dan kejadian hujan antara **Random Forest** dengan prakiraan resmi **BMKG** pada horizon waktu jangka pendek (3, 6, dan 24 jam)?

### 1.3 Tujuan Proyek
1. Membangun *pipeline* pengumpulan data prakiraan cuaca otomatis menggunakan **GitHub Actions** untuk Kelurahan Jebres, Mojosongo, dan Pucangsawit.
2. Mengevaluasi performa prediksi suhu dan klasifikasi hujan dari model **Random Forest** terhadap data historis **Open-Meteo**.
3. Membandingkan secara langsung tingkat akurasi **Random Forest** melawan prakiraan resmi **BMKG** (baik versi asli maupun versi yang telah dikoreksi biasnya untuk suhu, serta versi `tp` dan deskripsi cuaca untuk hujan).

### 1.4 Batasan Masalah
* Lokasi penelitian difokuskan pada 3 kelurahan di Kecamatan Jebres, Kota Surakarta: **Jebres** (`33.72.04.1010`), **Mojosongo** (`33.72.04.1011`), dan **Pucangsawit** (`33.72.04.1006`).
* Parameter cuaca yang dievaluasi difokuskan pada **prediksi suhu udara (°C)** (regresi) dan **prediksi kejadian hujan** (klasifikasi biner).
* Horizon waktu (*lead time*) yang diuji meliputi **3 jam**, **6 jam**, dan **24 jam** ke depan.
* Data aktual (*ground truth*) yang digunakan sebagai pembanding berasal dari data historis **Open-Meteo**, bukan dari stasiun penakar hujan fisik lokal di titik lokasi.

---

## BAB 2. DASAR TEORI

### 2.1 Algoritma *Random Forest*
*Random Forest* merupakan metode *ensemble learning* yang menggabungkan banyak pohon keputusan (*decision trees*) yang dilatih menggunakan teknik *bagging* (*bootstrap aggregating*).
* Pada kasus **regresi** (prediksi suhu), hasil akhir diperoleh dari rata-rata prediksi seluruh pohon.
* Pada kasus **klasifikasi** (prediksi hujan), hasil akhir ditentukan melalui mekanisme pemungutan suara mayoritas (*majority voting*).
Kelebihan utama *Random Forest* adalah kemampuannya menangkap hubungan non-linear antar variabel cuaca sekaligus tahan terhadap *overfitting*.

### 2.2 Metode *Baseline* Pembanding
Untuk memastikan model *machine learning* benar-benar mempelajari pola cuaca, performanya harus dibandingkan dengan *baseline* sederhana:
* **Persistensi (*Persistence*):** Mengasumsikan cuaca pada waktu mendatang akan sama persis dengan kondisi cuaca saat ini.
* **Klimatologi (*Climatology*):** Menggunakan nilai rata-rata atau frekuensi historis dari kondisi cuaca pada periode data latih sebagai tebakan tetap.

### 2.3 Metrik Evaluasi
* **Prediksi Suhu (Regresi), makin kecil makin baik:**
  * **MAE (*Mean Absolute Error*):** Rata-rata selisih absolut antara nilai prediksi dan nilai aktual dalam satuan °C.
  * **RMSE (*Root Mean Squared Error*):** Akar dari rata-rata kuadrat error, memberikan penalti lebih besar pada kesalahan prediksi yang ekstrem.
* **Prediksi Hujan (Klasifikasi), makin besar makin baik:**
  * **Precision:** Proporsi tebakan "hujan" yang benar-benar terjadi hujan di kenyataan.
  * **Recall:** Proporsi kejadian hujan aktual yang berhasil terdeteksi oleh model.
  * **F1-Score:** Rata-rata harmonis antara *Precision* dan *Recall*, digunakan sebagai metrik utama untuk data hujan yang tidak seimbang (*imbalanced*).

---

## BAB 3. METODOLOGI

### 3.1 Sumber Data
1. **Data Prakiraan Cuaca Resmi BMKG:** Diperoleh dari endpoint API publik BMKG (`https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode}`), mencakup variabel suhu (`t`), kelembapan (`hu`), tutupan awan (`tcc`), curah hujan (`tp`), kecepatan angin (`ws`), arah angin (`wd_deg`), kode cuaca (`weather`), dan deskripsi cuaca (`weather_desc`).
2. **Data Historis Pembanding (*Ground Truth*):** Diperoleh dari layanan **Open-Meteo** yang disimpan dalam `data/historis_openmeteo.csv`.

### 3.2 Arsitektur Pengumpulan Data Otomatis
Sistem dirancang berjalan tanpa intervensi manual menggunakan **GitHub Actions** melalui dua *workflow*:
* `.github/workflows/ambil_data.yml`: Menjalankan skrip `ambil_data.py` secara terjadwal setiap **6 jam sekali** (00:15, 06:15, 12:15, dan 18:15 UTC) untuk mengambil prakiraan 3 hari ke depan dan menyimpannya ke `data/jebres_forecast.csv`. Duplikasi dicegah menggunakan kunci unik (`adm4`, `utc_datetime`, `analysis_date`).
* `.github/workflows/update_historis.yml`: Menjalankan `ambil_data_historis.py` untuk memperbarui dataset historis Open-Meteo dan memadankannya menjadi `data/dataset_v1_bmkg_vs_aktual.csv`.

### 3.3 Temuan & Tantangan Data (*Data Quality Notes*)
Dalam proses eksplorasi data (EDA), ditemukan beberapa karakteristik penting yang memengaruhi tahap *preprocessing* dan evaluasi:
1. **Pergeseran Jam Prakiraan:** Titik `utc_datetime` pada respons API BMKG bergeser mengikuti waktu pengambilan data (misal 02:00, 03:00, 04:00 UTC), sehingga baris dengan `analysis_date` sama dapat memiliki stempel waktu berbeda. Hal ini ditangani saat tahap *preprocessing* dan deduplikasi.
2. **Resolusi Spasial Grid:** Prakiraan cuaca untuk Kelurahan Jebres dan Mojosongo tampak identik, mengindikasikan bahwa resolusi grid model numerik BMKG kemungkinan lebih kasar dibandingkan batas administratif tingkat kelurahan.
3. **Inkonsistensi Parameter Hujan vs Deskripsi:** Ditemukan kondisi di mana nilai curah hujan `tp > 0 mm` meskipun `weather_desc` tercatat `"Cerah"`. Untuk menjaga objektivitas evaluasi, performa BMKG pada klasifikasi hujan dibagi menjadi dua skema: **BMKG (dari `tp`)** dan **BMKG (dari deskripsi)**.

---

## BAB 4. HASIL DAN PEMBAHASAN

### 4.1 Evaluasi Model pada Data Historis (Open-Meteo)

#### A. Prediksi Suhu (Regresi)
| Lead Waktu | Metode | MAE (°C) | RMSE (°C) |
|---|---|---|---|
| 3 Jam | Persistensi | 2,17 | 2,76 |
| 3 Jam | Klimatologi | 0,93 | 1,27 |
| **3 Jam** | **Random Forest** | **0,55** | **0,78** |
| 6 Jam | Persistensi | 3,81 | 4,61 |
| 6 Jam | Klimatologi | 0,93 | 1,27 |
| **6 Jam** | **Random Forest** | **0,66** | **0,91** |
| 24 Jam | Persistensi | 0,74 | 1,08 |
| 24 Jam | Klimatologi | 0,93 | 1,27 |
| **24 Jam** | **Random Forest** | **0,68** | **0,94** |

**Analisis:**
Model **Random Forest** secara konsisten menghasilkan nilai MAE dan RMSE terendah di seluruh horizon waktu. Menariknya, metode **Persistensi** mengalami lonjakan error yang sangat besar pada horizon **6 jam** (MAE 3,81 °C) dibanding horizon 24 jam (MAE 0,74 °C). Hal ini disebabkan oleh siklus diurnal (harian) suhu udara: suhu pada jam tertentu cenderung sangat berbeda dari 6 jam sebelumnya (misalnya pagi ke siang atau siang ke malam), namun relatif mirip dengan jam yang sama pada hari berikutnya (24 jam).

#### B. Prediksi Kejadian Hujan (Klasifikasi)
| Lead Waktu | Metode | Precision | Recall | F1-Score |
|---|---|---|---|---|
| 3 Jam | Persistensi | 0,62 | 0,62 | 0,62 |
| 3 Jam | Klimatologi | 0,44 | 0,85 | 0,58 |
| **3 Jam** | **Random Forest** | **0,64** | **0,76** | **0,69** |
| 6 Jam | Persistensi | 0,50 | 0,50 | 0,50 |
| 6 Jam | Klimatologi | 0,44 | 0,85 | 0,58 |
| **6 Jam** | **Random Forest** | **0,58** | **0,76** | **0,66** |
| 24 Jam | Persistensi | 0,57 | 0,57 | 0,57 |
| 24 Jam | Klimatologi | 0,44 | 0,85 | 0,58 |
| **24 Jam** | **Random Forest** | **0,51** | **0,80** | **0,62** |

**Analisis:**
Pada klasifikasi hujan, **Random Forest** tetap mencetak skor F1 tertinggi di seluruh horizon waktu. Metode **Klimatologi** memiliki *recall* yang tinggi (0,85) namun *precision* sangat rendah (0,44) karena cenderung sering menebak hujan. Sementara itu, performa **Random Forest** mengalami penurunan bertahap seiring bertambahnya horizon waktu (F1 dari 0,69 pada 3 jam menjadi 0,62 pada 24 jam), mencerminkan sifat hujan tropis yang semakin sulit diprediksi dalam jangka lebih panjang.

---

### 4.2 Perbandingan Langsung: Random Forest vs BMKG

#### A. Perbandingan Prediksi Suhu (MAE dalam °C)
| Lead Waktu | Sampel (`n`) | Persistensi | Random Forest | BMKG (Asli) | BMKG (Terkoreksi Bias) |
|---|---|---|---|---|---|
| 3 Jam | 33 | 2,26 | **0,69** | 1,42 | 1,37 |
| 6 Jam | 54 | 2,34 | **0,98** | 1,75 | 1,44 |
| 24 Jam | 77 | 0,73 | **0,68** | 1,33 | 1,21 |

![Perbandingan MAE Suhu](grafik_perbandingan_mae_suhu.png)

**Analisis:**
Random Forest mengungguli prakiraan suhu BMKG secara signifikan pada seluruh horizon waktu. Bahkan setelah BMKG dikoreksi bias sistematisnya (*BMKG terkoreksi bias*), nilai MAE Random Forest masih jauh lebih rendah:
* **3 Jam:** MAE Random Forest (0,69 °C) lebih rendah sekitar **51%** dibanding BMKG asli (1,42 °C).
* **6 Jam:** MAE Random Forest (0,98 °C) lebih rendah sekitar **44%** dibanding BMKG asli (1,75 °C).
* **24 Jam:** MAE Random Forest (0,68 °C) lebih rendah sekitar **49%** dibanding BMKG asli (1,33 °C).

Keunggulan ini diduga kuat berasal dari sifat *local overfitting* yang positif, di mana Random Forest dilatih secara spesifik terhadap karakteristik suhu lokal Open-Meteo di koordinat Jebres, sementara BMKG menggunakan model cuaca numerik skala regional.

#### B. Perbandingan Prediksi Hujan (Klasifikasi)
| Lead Waktu | Sampel (`n`, jam hujan) | Metode | Precision | Recall | F1-Score |
|---|---|---|---|---|---|
| 3 Jam | 33 (11 hujan) | Persistensi | 0,45 | 0,45 | 0,45 |
| 3 Jam | 33 (11 hujan) | Random Forest | 0,43 | 0,55 | 0,48 |
| **3 Jam** | 33 (11 hujan) | **BMKG (dari `tp`)** | 0,43 | **0,82** | **0,56** |
| 3 Jam | 33 (11 hujan) | BMKG (dari deskripsi) | 0,45 | 0,45 | 0,45 |
| 6 Jam | 54 (28 hujan) | Persistensi | 0,31 | 0,14 | 0,20 |
| 6 Jam | 54 (28 hujan) | Random Forest | 0,74 | 0,71 | 0,727 |
| **6 Jam** | 54 (28 hujan) | **BMKG (dari `tp`)** | 0,69 | **0,79** | **0,733** |
| 6 Jam | 54 (28 hujan) | BMKG (dari deskripsi) | **0,81** | 0,61 | 0,694 |
| 24 Jam | 77 (22 hujan) | Persistensi | 0,35 | 0,32 | 0,33 |
| 24 Jam | 77 (22 hujan) | Random Forest | 0,41 | **0,68** | 0,508 |
| 24 Jam | 77 (22 hujan) | BMKG (dari `tp`) | 0,36 | 0,64 | 0,459 |
| **24 Jam** | 77 (22 hujan) | **BMKG (dari deskripsi)** | **0,59** | 0,45 | **0,513** |

![Perbandingan F1-Score Hujan](grafik_perbandingan_f1_hujan.png)

**Analisis:**
Berbeda dengan suhu yang relatif halus perubahannya, prediksi hujan jauh lebih menantang sehingga persaingan antara Random Forest dan BMKG berlangsung ketat:
* **Horizon 3 Jam:** BMKG (dari `tp`) unggul dengan F1 **0,56** berkat *recall* yang sangat tinggi (**0,82**). Artinya, dalam jangka sangat pendek, parameter curah hujan BMKG lebih sensitif menangkap potensi hujan lokal dibandingkan Random Forest (F1 0,48).
* **Horizon 6 Jam:** Performa **Random Forest** (**0,727**) nyaris identik dengan BMKG `tp` (**0,733**) dan bahkan mengungguli BMKG deskripsi (**0,694**). Pada horizon ini, *trade-off* *precision* (0,74) dan *recall* (0,71) dari Random Forest terlihat sangat seimbang.
* **Horizon 24 Jam:** **Random Forest** (**0,508**) berhasil melampaui BMKG `tp` (**0,459**) dan berada sangat dekat dengan BMKG deskripsi (**0,513**). Keunggulan utama Random Forest pada horizon ini terletak pada *recall* tertinggi (**0,68**), sedangkan BMKG deskripsi lebih konservatif dengan *precision* tinggi (**0,59**) namun *recall* rendah (**0,45**).

### 4.3 Uji Signifikansi Statistik (*Bootstrapping*) dan Keterbatasan Evaluasi
Untuk memastikan apakah perbedaan akurasi antara **Random Forest (RF)** dan **BMKG** benar-benar signifikan secara statistik atau hanya kebetulan akibat ukuran sampel yang terbatas, dilakukan pengujian *bootstrap* dengan interval kepercayaan (*Confidence Interval* / CI) 95%. Apabila rentang `[CI_bawah, CI_atas]` **tidak melewati angka 0**, maka perbedaan dianggap signifikan.

| Lead Waktu | Perbandingan | Selisih | CI Bawah | CI Atas | Sampel (`n`) | Jumlah Hari | Kesimpulan Statistik |
|---|---|---|---|---|---|---|---|
| 3 Jam | Suhu: BMKG − RF (MAE) | +0,731 | +0,278 | +1,308 | 33 | 13 | **Model lebih baik** |
| 3 Jam | Suhu: BMKG terkoreksi − RF (MAE) | +0,678 | +0,224 | +1,175 | 33 | 13 | **Model lebih baik** |
| 3 Jam | Hujan: RF − BMKG `tp` (F1) | −0,083 | −0,266 | +0,115 | 33 | 13 | Tidak dapat dibedakan |
| 3 Jam | Hujan: RF − BMKG deskripsi (F1) | +0,025 | −0,155 | +0,228 | 33 | 13 | Tidak dapat dibedakan |
| 6 Jam | Suhu: BMKG − RF (MAE) | +0,774 | +0,327 | +1,325 | 54 | 16 | **Model lebih baik** |
| 6 Jam | Suhu: BMKG terkoreksi − RF (MAE) | +0,459 | +0,066 | +0,991 | 54 | 16 | **Model lebih baik** |
| 6 Jam | Hujan: RF − BMKG `tp` (F1) | −0,006 | −0,103 | +0,076 | 54 | 16 | Tidak dapat dibedakan |
| 6 Jam | Hujan: RF − BMKG deskripsi (F1) | +0,033 | −0,054 | +0,118 | 54 | 16 | Tidak dapat dibedakan |
| 24 Jam | Suhu: BMKG − RF (MAE) | +0,652 | +0,320 | +0,983 | 77 | 15 | **Model lebih baik** |
| 24 Jam | Suhu: BMKG terkoreksi − RF (MAE) | +0,538 | +0,199 | +0,849 | 77 | 15 | **Model lebih baik** |
| 24 Jam | Hujan: RF − BMKG `tp` (F1) | +0,049 | −0,070 | +0,152 | 77 | 15 | Tidak dapat dibedakan |
| 24 Jam | Hujan: RF − BMKG deskripsi (F1) | −0,004 | −0,200 | +0,177 | 77 | 15 | Tidak dapat dibedakan |

**Interpretasi:**
1. **Prediksi Suhu Signifikan Lebih Baik:** Seluruh nilai `CI_bawah` untuk perbandingan suhu bernilai positif (berkisar antara **+0,066 °C** hingga **+0,327 °C**), baik melawan BMKG asli maupun BMKG yang telah dikoreksi biasnya. Hal ini membuktikan secara statistik bahwa keunggulan **Random Forest** dalam menurunkan error suhu adalah **nyata dan konsisten** di seluruh horizon waktu (3, 6, dan 24 jam).
2. **Prediksi Hujan Setara Secara Statistik:** Meskipun nilai titik F1-Score terlihat saling unggul tipis di beberapa horizon (misalnya BMKG `tp` lebih tinggi pada 3 jam dan RF lebih tinggi pada 24 jam), seluruh rentang interval kepercayaan melewati angka **0**. Oleh karena itu, performa klasifikasi hujan antara **Random Forest** dan **BMKG** **belum dapat dibedakan secara statistik**.
3. **Keterbatasan Jumlah Data:** Evaluasi langsung ini dilakukan pada rentang waktu yang masih relatif singkat (**13 hingga 16 hari** dengan `n = 33` sampai `77` sampel). Pengumpulan data jangka panjang lintas musim (hujan dan kemarau) diperlukan untuk mempersempit interval kepercayaan pada klasifikasi hujan.

## BAB 5. PENUTUP

### 5.1 Kesimpulan
1. Sistem pengumpulan data prakiraan cuaca otomatis dari API Data Terbuka BMKG dan data pembanding Open-Meteo berhasil diimplementasikan secara otomatis menggunakan **GitHub Actions**.
2. Pada pengujian data historis, **Random Forest** konsisten mengungguli *baseline* Persistensi dan Klimatologi untuk seluruh horizon waktu (3, 6, dan 24 jam), baik pada regresi suhu maupun klasifikasi hujan.
3. Dalam perbandingan langsung melawan **BMKG**, Random Forest **unggul telak pada prediksi suhu** dengan penurunan MAE hampir 44%–51% dibandingkan BMKG asli (dan tetap jauh lebih baik dibanding BMKG terkoreksi bias).
4. Untuk **prediksi hujan**, BMKG (parameter `tp`) lebih unggul pada horizon 3 jam, sedangkan Random Forest mampu menyaingi BMKG pada horizon 6 jam dan melampaui BMKG `tp` pada horizon 24 jam.

### 5.2 Saran Pengembangan
1. **Perpanjangan Durasi Pengumpulan Data:** Membiarkan *workflow* GitHub Actions berjalan lebih lama agar jumlah sampel evaluasi melintasi berbagai kondisi musim di Surakarta.
2. **Eksplorasi Model Lanjutan:** Menguji algoritma *machine learning* dan *deep learning* lain yang dirancang untuk deret waktu (*time series*), seperti **XGBoost**, **LightGBM**, atau **LSTM**.
3. **Kalibrasi dan Pendekatan *Hybrid*:** Menggabungkan (*stacking*) keluaran prakiraan BMKG sebagai salah satu fitur input ke dalam model *machine learning* lokal guna memanfaatkan keunggulan fisik model BMKG dan presisi lokal *machine learning*.

---

## DAFTAR PUSTAKA & ATRIBUSI DATA
1. Badan Meteorologi, Klimatologi, dan Geofisika (BMKG). *Data Terbuka Prakiraan Cuaca*. Diakses dari: `https://data.bmkg.go.id/prakiraan-cuaca/` dan `https://api.bmkg.go.id/publik/prakiraan-cuaca`.
2. Open-Meteo. *Free Weather API & Historical Weather Data*. Diakses dari: `https://open-meteo.com/`.
3. Pedregosa, F., dkk. (2011). *Scikit-learn: Machine Learning in Python*. Journal of Machine Learning Research, 12, 2825–2830.

**Atribusi:** Seluruh data prakiraan cuaca resmi bersumber dari BMKG (Badan Meteorologi, Klimatologi, dan Geofisika), dan data historis pembanding bersumber dari Open-Meteo.
