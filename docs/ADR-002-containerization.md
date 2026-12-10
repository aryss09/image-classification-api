# ADR-002: Pemilihan Docker sebagai Lingkungan Deployment
**Tanggal:** 10 Desember 2026

### 1. Konteks
Image Classification API membutuhkan lingkungan eksekusi yang konsisten untuk menjalankan Python, FastAPI, PyTorch, Torchvision, Pillow dan model pretrained MobileNetV2.

Sistem perlu dikemas agar dapat dijalankan tanpa menginstal seluruh dependensi aplikasi secara manual pada sistem host.

### 2. Keputusan
Memilih **Docker** sebagai teknologi containerization dan deployment.

Seluruh dependensi aplikasi, runtime Python, source code serta bobot pretrained MobileNetV2 dikemas dalam Docker image menggunakan satu Dockerfile.

### 3. Alternatif yang Ditolak
**Python Virtual Environment (venv)** dipertimbangkan sebagai alternatif untuk mengisolasi dependensi Python.

Namun, venv masih bergantung pada instalasi Python dan konfigurasi lingkungan pada sistem host. Oleh karena itu, venv tidak dipilih sebagai mekanisme deployment utama.

### 4. Alasan Pemilihan
Docker menyediakan lingkungan eksekusi yang terisolasi dan konsisten. Aplikasi dapat dijalankan melalui Docker container pada sistem yang mendukung Docker tanpa mengatur dependensi Python secara manual.

Selain itu, Docker memudahkan proses deployment dan reproduksi lingkungan aplikasi.

### 5. Konsekuensi
1) Seluruh dependensi dapat dikemas dalam Docker image.
2) Deployment menjadi lebih konsisten.
3) Aplikasi dapat dijalankan melalui satu perintah Docker.
4) Ukuran image relatif besar karena menyertakan PyTorch dan Torchvision.
5) Proses build membutuhkan koneksi internet untuk mengunduh dependensi dan bobot pretrained.

### KESIMPULAN
Docker dipilih karena menyediakan lingkungan deployment yang konsisten, terisolasi, dan mudah direproduksi.
