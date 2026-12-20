# Laporan Proyek Kecerdasan Buatan
## Prediksi Cuaca Jangka Pendek Kelurahan Jebres, Surakarta

**Disusun oleh:**
1. Lucky Aziz Putra Pratama *(Data Pipeline & Automation)*
2. Dustin Budi Sunjoyo *(EDA & Machine Learning Modeling)*
3. Julian Fikri Rahmat Fajri *(Demo, Laporan & Presentasi)*

---

## 1. Pendahuluan
### 1.1 Latar Belakang
Cuaca jangka pendek sangat memengaruhi aktivitas masyarakat dan kegiatan di wilayah Kelurahan Jebres, Kota Surakarta. Saat ini, prakiraan cuaca resmi disediakan oleh BMKG. Namun, dengan tersedianya data terbuka dan teknik *machine learning*, kita dapat menguji apakah model kecerdasan buatan yang dilatih dengan data historis lokal dapat menyaingi atau melengkapi akurasi prakiraan resmi tersebut.

### 1.2 Tujuan
1. Membangun sistem pengumpulan data prakiraan cuaca BMKG secara otomatis untuk wilayah Jebres, Mojosongo, dan Pucangsawit.
2. Melatih model *machine learning* untuk memprediksi cuaca jangka pendek.
3. Membandingkan tingkat akurasi antara prediksi model *machine learning* tim dengan prakiraan resmi BMKG terhadap data historis aktual (*ground truth*).

---

## 2. Metodologi & Sumber Data
### 2.1 Sumber Data
* **Data Prakiraan (BMKG):** Diambil melalui API Data Terbuka BMKG (`api.bmkg.go.id`) untuk 3 kelurahan di Kecamatan Jebres:
  * Jebres (`33.72.04.1010`)
  * Mojosongo (`33.72.04.1011`)
  * Pucangsawit (`33.72.04.1006`)
* **Data Historis Pembanding (*Ground Truth*):** `[Isi sumber final: Open-Meteo / NASA POWER]`

### 2.2 Arsitektur Pengumpulan Data
Pengambilan data dilakukan secara otomatis menggunakan **GitHub Actions** yang menjalankan skrip `ambil_data.py` setiap 6 jam sekali (`00:15, 06:15, 12:15, 18:15 UTC`). Data disimpan ke dalam `data/jebres_forecast.csv` dengan mekanisme penghapusan duplikat berdasarkan kunci (`adm4`, `utc_datetime`, `analysis_date`).

### 2.3 Temuan & Tantangan Data
Selama proses pengumpulan data, ditemukan beberapa catatan penting:
* **Pergeseran jam prakiraan:** Titik jam prakiraan (`utc_datetime`) bergeser mengikuti waktu pengambilan data, sehingga perlu dirapikan saat *preprocessing*.
* **Identitas data antar kelurahan:** Prakiraan untuk Jebres dan Mojosongo tampak identik (diduga karena resolusi grid BMKG lebih besar dari batas kelurahan).
* **Inkonsistensi label hujan:** Nilai curah hujan (`tp`) terkadang > 0 mm meskipun deskripsi cuaca (`weather_desc`) tercatat `"Cerah"`.

---

## 3. Pemodelan & Evaluasi
*(Bagian ini diisi setelah Dustin menyelesaikan eksperimen di folder `notebooks/`)*

### 3.1 Preprocessing & Fitur
* Metode penanganan duplikat dan nilai kosong: `[Isi dari Dustin]`
* Definisi ambang batas "hujan": `[Misal: tp > 0.5 mm]`

### 3.2 Model yang Digunakan
* Model 1: `[Contoh: Random Forest / XGBoost / LSTM]`
* Model 2: `[Contoh: Regresi Linear / Decision Tree]`

### 3.3 Perbandingan Akurasi (Model AI vs BMKG)
| Model / Sumber | MAE Suhu (°C) | Akurasi Hujan (%) | Catatan |
|---|---|---|---|
| **BMKG (Resmi)** | `[isi]` | `[isi]` | Baseline pembanding |
| **Model AI Tim** | `[isi]` | `[isi]` | `[isi]` |

*(Sisipkan gambar grafik perbandingan dari notebook di sini)*

---

## 4. Demonstrasi Aplikasi
Demo interaktif proyek ini dapat diakses pada folder `app/` menggunakan `[Nama framework, misal: Streamlit]`. Aplikasi menampilkan grafik perbandingan prakiraan cuaca dan fitur prediksi jangka pendek untuk wilayah Jebres.

---

## 5. Kesimpulan
`[Tulis 2-3 kalimat kesimpulan: apakah model AI tim lebih akurat dari BMKG, atau apa keterbatasannya, dan saran untuk pengembangan berikutnya.]`
