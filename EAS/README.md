<div align="center">

# Robot Kendali Visual berbasis YOLOv8

Deteksi objek real-time dengan webcam untuk mengendalikan gerak robot ESP32 melalui USB Serial.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8n-Ultralytics-00FFFF)
![ESP32](https://img.shields.io/badge/ESP32-Arduino-E7352C?logo=arduino&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5.1-5C3EE8?logo=opencv&logoColor=white)

UAS Robotika | [Nama] | [NIM] | [Kampus]

</div>

---

## Cara Kerja

Webcam membaca frame secara kontinu, lalu model YOLOv8n di laptop mendeteksi objek dengan ambang confidence `0.5`. Hasil deteksi dipetakan menjadi perintah karakter tunggal yang dikirim lewat USB Serial (`115200` baud) ke ESP32 untuk menggerakkan motor.

| Objek terdeteksi | Keputusan | Perintah | Aksi robot |
| --- | --- | --- | --- |
| Tidak ada | `FORWARD` | `1` | Maju |
| Buku (`book`) | `TURN_LEFT` | `2` | Belok kiri |
| Botol (`bottle`) | `TURN_RIGHT` | `3` | Belok kanan |
| HP (`cell phone`) | `STOP` | `0` | Berhenti (prioritas tertinggi) |
| Kamera gagal | `STOP_CAMERA_FAIL` | `0` | Berhenti (fail-safe) |

## Arsitektur Sistem

```mermaid
flowchart LR
    A[Webcam] --> B[Laptop<br/>Python + YOLOv8n]
    B -->|USB Serial 115200 baud| C[ESP32]
    C --> D[Driver L298N]
    D --> E[Motor kiri dan kanan]
    B --> F[results/log_uji.csv]
```

Inferensi YOLOv8n dijalankan di laptop karena ESP32 tidak memiliki memori dan daya komputasi yang cukup. ESP32 hanya menerima karakter perintah (`1`, `2`, `3`, `4`, `0`) dan mengubahnya menjadi sinyal digital ke driver L298N.

## Perangkat Keras

| Komponen | Keterangan |
| --- | --- |
| Mikrokontroler | ESP32 DevKit (DOIT ESP32 DEVKIT V1) |
| Driver motor | L298N |
| Penggerak | 2 motor DC, sasis akrilik 2 lantai |
| Kamera | Webcam USB (index `2` pada konfigurasi default) |
| Catu daya | Adaptor DC 1,5-12 V |

Pemetaan pin ESP32 ke L298N:

| Motor | IN1 | IN2 | EN |
| --- | --- | --- | --- |
| Kiri | 22 | 23 | 21 |
| Kanan | 17 | 18 | 16 |

## Menjalankan Proyek

1. Pasang dependensi Python:

```bash
pip install -r requirements.txt
```

2. Unggah firmware ke ESP32:
   Buka `esp32_motor_driver/esp32_motor_driver.ino` di Arduino IDE, pilih board **DOIT ESP32 DEVKIT V1**, lalu unggah. Tahan tombol **BOOT** saat muncul pesan `Connecting...`.

3. Uji motor lewat Serial Monitor (opsional):
   Buka Serial Monitor pada `115200` baud dan kirim `1`, `2`, `3`, `4`, atau `0`. Tutup Serial Monitor sebelum menjalankan skrip Python agar port serial tidak terkunci.

4. Pratinjau deteksi tanpa robot:

```bash
py detect_preview.py
```

5. Jalankan kendali robot:

```bash
py robot_controller.py
```

6. Jalankan mode uji dengan pencatatan label ke `results/log_uji.csv`:

```bash
py robot_controller.py <kondisi> <objek_sebenarnya>
# contoh:
py robot_controller.py jarak60 botol
```

Pilihan label objek: `botol`, `buku`, `hp`, `kosong`. Tekan `q` pada jendela pratinjau untuk berhenti; skrip akan otomatis mengirim perintah `0` sebelum menutup koneksi serial.

> Sesuaikan konstanta `PORT` (`COM3`) dan `CAMERA` (`2`) di `robot_controller.py` serta index kamera di `detect_preview.py` bila berbeda di perangkat Anda.

## Hasil Pengujian

### Akurasi per Objek

Data uji dicatat setiap 1 detik ke `results/log_uji.csv`.

## Model dan Format Log

Proyek ini memakai model `yolov8n.pt` pretrained (dataset COCO, 80 kelas) tanpa pelatihan ulang, dengan tiga kelas aktif: `bottle`, `book`, dan `cell phone`.

Struktur kolom pada `results/log_uji.csv`:

| Kolom | Keterangan |
| --- | --- |
| `timestamp` | Waktu pencatatan (ISO 8601) |
| `kondisi` | Label kondisi pengujian dari argumen CLI |
| `expected` | Objek acuan dari argumen CLI |
| `detected` | Kelas yang terdeteksi atau `none` |
| `confidence` | Skor keyakinan deteksi tertinggi |
| `action` | Aksi yang dikirim ke ESP32 |
| `benar` | `1` jika `detected == expected`, selain itu `0` |
| `inference_ms` | Durasi inferensi model dalam milidetik |

## Struktur Repositori

```text
.
├── esp32_motor_driver/
│   └── esp32_motor_driver.ino   # Firmware motor ESP32 (perintah 1/2/3/4/0)
├── report/                      # Draf laporan
├── results/                     # Log pengujian CSV
├── detect_preview.py            # Pratinjau deteksi kamera tanpa koneksi serial
├── requirements.txt             # Dependensi Python
├── robot_controller.py          # Deteksi, kendali serial, dan pencatatan CSV
├── yolov8n.pt                   # Bobot model YOLOv8n
└── README.md
```

## Keterbatasan dan Pengembangan

Keterbatasan saat ini:

- Model COCO bersifat umum sehingga objek tipis seperti buku yang menghadap samping lebih sulit dikenali.
- Pengujian berlangsung di ruangan terang pada jarak terbatas.
- Angka waktu inferensi belum mencakup latensi pembacaan kamera dan transmisi serial.
- Kamera dan ESP32 masih terhubung kabel ke laptop sehingga ruang gerak robot terbatas.

Rencana pengembangan:

- Melatih ulang model dengan dataset khusus agar deteksi objek lebih stabil.
- Mengganti koneksi USB Serial dengan komunikasi nirkabel (Wi-Fi) pada ESP32.
- Menguji sistem pada variasi pencahayaan, jarak, dan latar belakang.

## Referensi

- Arvio, Y., Kusuma, D. T., & Sangadji, I. B. (2025). _Implementation of YOLO V8 Algorithm in Organic and Anorganic Waste Detection Application for Waste to Energy Management._ Jurnal E-Komtek, 9(1), 169-181.
- [Dokumentasi Ultralytics YOLOv8](https://docs.ultralytics.com)

---