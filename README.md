# Image Classification API
REST API untuk mengklasifikasikan gambar menggunakan **FastAPI**, **PyTorch**, dan model **MobileNetV2 pretrained ImageNet** dari Torchvision. Aplikasi dijalankan di dalam Docker container dan tidak melakukan training model.

## Daftar Isi
- [Fitur](#fitur)
- [Arsitektur](#arsitektur)
- [Teknologi](#teknologi)
- [Struktur Proyek](#struktur-proyek)
- [Persyaratan](#persyaratan)
- [Menjalankan dengan Docker](#menjalankan-dengan-docker)
- [Penggunaan API](#penggunaan-api)
- [Pengujian](#pengujian)
- [Dokumen ADR](#dokumen-adr)
- [Penanganan Masalah](#penanganan-masalah)
- [Batasan](#batasan)

## Fitur
- Menerima gambar melalui endpoint `POST /predict`.
- Melakukan preprocessing gambar sebelum inferensi.
- Menggunakan MobileNetV2 pretrained dengan bobot ImageNet.
- Menghasilkan lima prediksi teratas yang berisi ID kelas, label, dan confidence.
- Menyediakan endpoint `GET /health` untuk memeriksa status layanan.
- Menjalankan aplikasi dalam Docker container.
- Tidak memerlukan training atau fine-tuning model.

## Arsitektur
Alur pemrosesan aplikasi:
1. Client mengirim gambar ke endpoint `POST /predict` menggunakan `multipart/form-data`.
2. FastAPI memvalidasi file dan membacanya sebagai gambar.
3. Pillow mengonversi gambar ke format RGB.
4. Transformasi bawaan `MobileNet_V2_Weights.DEFAULT` melakukan preprocessing sesuai bobot pretrained.
5. MobileNetV2 menjalankan inferensi menggunakan PyTorch.
6. API mengambil lima kelas dengan probabilitas tertinggi dan mengembalikannya dalam format JSON.

Model dimuat ketika aplikasi mulai berjalan. Pada konfigurasi Docker yang digunakan, PyTorch dan Torchvision dipasang untuk CPU, sehingga inferensi dijalankan menggunakan CPU.

## Teknologi
1) Python 3.11       : Runtime aplikasi di dalam container
2) FastAPI           : Membangun REST API
3) Uvicorn           : Menjalankan aplikasi ASGI
4) PyTorch           :  Menjalankan inferensi model
5) Torchvision       : Menyediakan MobileNetV2 dan bobot pretrained
6) Pillow            : Membaca dan mengonversi gambar
7) Docker            : Mengemas dan menjalankan aplikasi

## Struktur Proyek
Struktur direktori utama:
image-classification-api/
├── app/
│   ├── client.py
│   ├── main.py
│   ├── model.py
│   └── schemas.py
├── docs/
│   ├── ADR-001-model-selection.md
│   └── ADR-002-containerization.md
├── Dockerfile
├── requirements.txt
└── .dockerignore

Keterangan:
1) `app/main.py`: inisialisasi FastAPI dan definisi endpoint.
2) `app/model.py`: memuat MobileNetV2 dan menjalankan inferensi.
3) `app/schemas.py`: mendefinisikan skema respons API.
4) `app/client.py`: skrip client untuk mengirim gambar ke API, apabila digunakan.
5) `Dockerfile`: instruksi untuk membangun Docker image.
6) `requirements.txt`: dependensi aplikasi selain PyTorch dan Torchvision yang dipasang secara khusus melalui Dockerfile.
7) `.dockerignore`: mengecualikan file dan direktori yang tidak perlu dikirim sebagai build context.
8) `docs/`: menyimpan dokumen Architecture Decision Record.

## Kebutuhan Perangkat Lunak
1) Linux, Windows, atau macOS yang mendukung Docker.
2) Docker Engine atau Docker Desktop sudah terpasang dan berjalan.
3) Koneksi internet saat pertama kali membangun image untuk mengunduh base image, paket Python, dan bobot pretrained MobileNetV2.
4) Port `8000` tersedia pada host.

Periksa instalasi Docker:
```bash
docker --version
docker ps
```

Jika pengguna Linux mendapatkan pesan `permission denied` saat mengakses Docker daemon, pastikan Docker daemon berjalan dan akun memiliki izin untuk menggunakan Docker. Sebagai alternatif sementara, jalankan perintah Docker dengan `sudo`.

## Menjalankan dengan Docker
Jalankan semua perintah berikut dari direktori utama proyek, yaitu `image-classification-api/`.
### 1. Bangun Docker image
```bash
docker build -t image-classification-api:latest .
```
Pada tahap build, Docker akan:
1. Menggunakan base image Python 3.11 slim.
2. Menginstal PyTorch dan Torchvision versi CPU.
3. Menginstal dependensi aplikasi dari `requirements.txt`.
4. Mengunduh bobot pretrained MobileNetV2 ke direktori cache Torch.
5. Menyalin source code aplikasi ke dalam image.

Pengunduhan bobot memerlukan koneksi internet. Bobot disiapkan saat proses build agar container tidak perlu mengunduhnya kembali ketika mulai berjalan.

### 2. Jalankan container
```bash
docker run -d \
  --name image-classifier \
  -p 8000:8000 \
  image-classification-api:latest
```

Keterangan:
1) `-d`: menjalankan container di latar belakang.
2) `--name image-classifier`: memberi nama container.
3) `-p 8000:8000`: memetakan port 8000 host ke port 8000 container.

Pastikan karakter garis miring terbalik (`\`) menjadi karakter terakhir pada setiap baris perintah, tanpa spasi setelahnya.

### 3. Periksa status container
```bash
docker ps
```

Container yang berhasil berjalan akan menampilkan status `Up` dan pemetaan port `8000`.

### 4. Periksa log aplikasi
```bash
docker logs image-classifier
```

Log awal yang diharapkan mencakup informasi bahwa MobileNetV2 berhasil dimuat, jumlah kelas ImageNet sebanyak 1.000, dan Uvicorn berjalan pada `http://0.0.0.0:8000`.

### 5. Hentikan dan hapus container
```bash
docker stop image-classifier
docker rm image-classifier
```

Apabila container dengan nama tersebut sudah ada dan perlu dibuat ulang:

```bash
docker rm -f image-classifier
```

Kemudian jalankan kembali perintah `docker run`.

## Penggunaan API
Base URL saat aplikasi berjalan di komputer lokal:
```text
http://localhost:8000
```

### 1. GET `/health`
Memeriksa status layanan.

**Request:**
```http
GET /health
```

**Contoh menggunakan curl:**
```bash
curl http://localhost:8000/health
```

**Contoh respons:**
```json
{
  "status": "healthy",
  "model": "MobileNetV2"
}
```

Respons tersebut menunjukkan bahwa endpoint health check dapat diakses dan aplikasi melaporkan model MobileNetV2.

### 2. POST `/predict`
Mengunggah gambar untuk diklasifikasikan. Endpoint menerima file melalui `multipart/form-data` dengan nama field `file`. Implementasi menerima format JPEG, PNG, dan WEBP serta membatasi ukuran file hingga 10 MB.

**Request:**

```http
POST /predict
Content-Type: multipart/form-data
```

**Contoh menggunakan curl:**
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "accept: application/json" \
  -F "file=@/path/to/image.jpeg"
```

Ganti `/path/to/image.jpeg` dengan lokasi gambar yang tersedia di komputer.

**Contoh respons:**
```json
{
  "filename": "image.jpeg",
  "model": "MobileNetV2",
  "predictions": [
    {
      "class_id": 281,
      "label": "tabby",
      "confidence": 10.66
    },
    {
      "class_id": 285,
      "label": "Egyptian cat",
      "confidence": 8.36
    },
    {
      "class_id": 282,
      "label": "tiger cat",
      "confidence": 4.94
    },
    {
      "class_id": 283,
      "label": "Persian cat",
      "confidence": 4.13
    },
    {
      "class_id": 287,
      "label": "lynx",
      "confidence": 1.97
    }
  ]
}
```

Contoh di atas menggunakan hasil salah satu pengujian proyek. Hasil aktual akan bergantung pada gambar yang diunggah.

Keterangan field:
1) `filename`       : Nama file yang diunggah |
2) `model`          : Model yang digunakan untuk inferensi |
3) `predictions`    : Daftar lima prediksi dengan probabilitas tertinggi |
4) `class_id`       : Indeks kelas ImageNet |
5) `label`          : Nama kelas hasil prediksi |
6) `confidence`     : Probabilitas softmax dalam persen |
Nilai `confidence` merupakan probabilitas keluaran softmax. Nilai tersebut bukan jaminan bahwa prediksi benar dan tidak selalu menunjukkan tingkat keyakinan yang telah dikalibrasi.

### 3. Dokumentasi interaktif Swagger UI
Setelah container berjalan, buka alamat berikut pada browser:
```text
http://localhost:8000/docs
```

Langkah pengujian `POST /predict` melalui Swagger UI:
1. Buka endpoint `POST /predict`.
2. Klik **Try it out**.
3. Pilih file gambar pada field `file`.
4. Klik **Execute**.
5. Periksa status HTTP dan JSON pada bagian **Responses**.

## Pengujian
Berikut daftar pemeriksaan yang digunakan untuk memvalidasi implementasi:

|No| Komponen          | Kriteria keberhasilan                                     |
|1 | Docker image      | Image `image-classification-api:latest` berhasil dibuat   |
|2 | Docker container  | Container `image-classifier` berstatus `Up`               |
|3 | Pemuatan model    | Log menunjukkan MobileNetV2 berhasil dimuat               |
|4 | GET `/health`     | Mengembalikan status `healthy` dan nama model             |
|5 | POST `/predict`   | Menerima gambar dan mengembalikan daftar prediksi         |
|6 | Respons JSON      | Memuat nama file, model, label, dan confidence            |
|7 | Dokumentasi       | Dua dokumen ADR tersedia di direktori `docs/`             |

Pengujian yang telah dilakukan pada proyek ini menunjukkan bahwa container berjalan, model MobileNetV2 berhasil dimuat pada CPU, endpoint `GET /health` mengembalikan `{"status":"healthy","model":"MobileNetV2"}`, dan endpoint `POST /predict` menghasilkan lima prediksi teratas.

## Dokumen ADR
Dua dokumen Architecture Decision Record (ADR) menjelaskan keputusan teknologi yang digunakan dalam proyek.

### ADR-001: Pemilihan Model
File: `docs/ADR-001-model-selection.md`

Dokumen ini menjelaskan alasan pemilihan MobileNetV2 pretrained dibandingkan ResNet50. Pertimbangannya mencakup efisiensi komputasi, ukuran model, dan kesesuaian untuk inferensi pada CPU.

### ADR-002: Pemilihan Teknologi Deployment
File: `docs/ADR-002-containerization.md`

Dokumen ini menjelaskan alasan pemilihan Docker dibandingkan penggunaan Python Virtual Environment sebagai pendekatan deployment. Pertimbangannya mencakup konsistensi lingkungan, isolasi dependensi, dan kemudahan menjalankan aplikasi.

## Penanganan Masalah
### Docker menampilkan `permission denied`
Pastikan Docker daemon berjalan:

```bash
sudo systemctl start docker
```

Uji akses Docker:

```bash
docker ps
```

Jika akses tanpa `sudo` belum tersedia, gunakan `sudo` pada perintah Docker atau konfigurasi hak akses pengguna sesuai kebijakan keamanan sistem.

### Docker menampilkan `Unable to find image`
Pesan ini berarti image belum tersedia secara lokal. Bangun image terlebih dahulu:

```bash
docker build -t image-classification-api:latest .
```

Lalu periksa:

```bash
docker images
```

### Nama container sudah digunakan
Hapus container lama:

```bash
docker rm -f image-classifier
```

Setelah itu, jalankan kembali container.

### Port 8000 sudah digunakan
Periksa proses atau container yang menggunakan port tersebut. Jika perlu, ubah port host, misalnya menjadi `8001`:

```bash
docker run -d \
  --name image-classifier \
  -p 8001:8000 \
  image-classification-api:latest
```

Akses API melalui `http://localhost:8001`.
### Model gagal mengunduh bobot pretrained
Pastikan koneksi internet tersedia saat menjalankan `docker build`. Proses build memerlukan akses untuk mengunduh bobot MobileNetV2 dari sumber resmi Torchvision.

## Batasan
1) Model menggunakan 1.000 kategori ImageNet. Model tidak secara khusus dilatih untuk kategori di luar kelas-kelas tersebut.
2) Proyek menggunakan bobot pretrained dan tidak melakukan training atau fine-tuning.
3) Konfigurasi Docker yang disediakan menggunakan PyTorch dan Torchvision versi CPU.
4) Confidence merupakan probabilitas softmax dan bukan metrik akurasi model.
5) Proyek ini merupakan implementasi dasar untuk demonstrasi klasifikasi gambar, bukan layanan produksi dengan autentikasi, rate limiting, monitoring, atau pemrosesan asinkron.

## Lisensi dan Penggunaan Model
Aplikasi ini menggunakan MobileNetV2 dan bobot pretrained yang disediakan oleh Torchvision. Perhatikan ketentuan lisensi dan penggunaan dari pustaka serta bobot model yang digunakan ketika mendistribusikan atau mengembangkan proyek lebih lanjut.
