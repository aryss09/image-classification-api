# ADR-001: Pemilihan Model Pretrained untuk Image Classification API
**Tanggal:** 10 Desember 2026

### 1. Konteks
Sistem membutuhkan model deep learning untuk melakukan klasifikasi gambar melalui REST API. Implementasi menggunakan model pretrained dari Torchvision tanpa melakukan training ulang.

Model harus memiliki kemampuan klasifikasi yang baik serta kebutuhan komputasi yang relatif rendah agar dapat dijalankan dalam Docker container.

### 2. Keputusan
Memilih **MobileNetV2 pretrained ImageNet** dari Torchvision sebagai model klasifikasi gambar.

Model menggunakan bobot `MobileNet_V2_Weights.DEFAULT` sehingga dapat langsung melakukan inference terhadap 1.000 kategori ImageNet.

### 3. Alternatif yang Ditolak
**ResNet50** dipertimbangkan sebagai alternatif karena memiliki arsitektur deep learning dengan residual connections. Namun, ResNet50 memiliki kompleksitas komputasi dan kebutuhan sumber daya yang lebih besar dibandingkan MobileNetV2.

### 4. Alasan Pemilihan
MobileNetV2 menggunakan depthwise separable convolution dan inverted residual structure untuk mengurangi kompleksitas komputasi.

Arsitektur tersebut sesuai untuk layanan klasifikasi gambar yang membutuhkan model relatif ringan dan dapat dijalankan menggunakan CPU.

### 5. Konsekuensi
1) Model dapat digunakan tanpa training ulang.
2) Kebutuhan komputasi relatif rendah.
3) Mendukung klasifikasi 1.000 kategori ImageNet.
4) Performa klasifikasi tetap bergantung pada karakteristik gambar yang diberikan.

### KESIMPULAN
MobileNetV2 dipilih karena menawarkan keseimbangan antara kemampuan klasifikasi dan efisiensi komputasi untuk implementasi Image Classification API.
