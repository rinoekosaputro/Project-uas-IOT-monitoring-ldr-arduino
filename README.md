# Monitoring Intensitas Cahaya dengan Sensor LDR

![Arduino](https://img.shields.io/badge/Arduino-00979D?logo=arduino&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-live%20plot-11557c)
![License](https://img.shields.io/badge/license-MIT-green)

Proyek IoT sederhana untuk membaca intensitas cahaya dengan **modul sensor LDR**, menampilkannya sebagai **grafik real-time** di komputer, dan merekam datanya ke **dataset CSV** serta **gambar PNG**.

![Tampilan grafik](contoh/grafik.png)

> Ganti `contoh/grafik.png` dengan tangkapan layar grafik kamu sendiri (lihat bagian [Screenshot](#screenshot)).

## Daftar Isi

- [Cara Kerja](#cara-kerja)
- [Fitur](#fitur)
- [Komponen](#komponen)
- [Wiring](#wiring)
- [Instalasi dan Penggunaan](#instalasi-dan-penggunaan)
- [Format Data](#format-data)
- [Struktur Proyek](#struktur-proyek)
- [Menggunakan ESP32](#menggunakan-esp32)
- [Pemecahan Masalah](#pemecahan-masalah)
- [Screenshot](#screenshot)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)

## Cara Kerja

```
Modul LDR --> Arduino (A0) --USB/Serial--> Python (cerah.py) --> Grafik live + CSV + PNG
```

1. Arduino membaca nilai analog sensor 10 kali, lalu merata-ratakannya untuk mengurangi noise.
2. Nilai diubah menjadi persentase (100% = paling terang) dan dikirim lewat Serial (115200 baud).
3. Skrip Python membaca data, menggambar grafik live, dan menyimpannya ke CSV.

## Fitur

- Grafik live dua panel: nilai ADC dan intensitas cahaya (%)
- Dataset CSV otomatis (`data_sensor_<waktu>.csv`)
- Grafik tersimpan sebagai PNG saat jendela ditutup
- Data ditulis ke disk tiap baris, aman jika program tertutup mendadak
- Jendela waktu dan jumlah titik grafik dapat diatur lewat variabel di skrip

## Komponen

| Komponen | Keterangan |
|----------|------------|
| Arduino Uno / Nano / Mega | ADC 10-bit (0-1023) |
| Modul sensor LDR | Pin VCC, GND, AO (DO tidak dipakai) |
| Kabel USB data | Bukan kabel charging saja |
| Komputer | Python 3.8 atau lebih baru |

## Wiring

| Modul LDR | Arduino |
|-----------|---------|
| VCC | 5V |
| GND | GND |
| AO | A0 |

## Instalasi dan Penggunaan

**1. Clone repository**

```bash
git clone https://github.com/USERNAME/NAMA-REPO.git
cd NAMA-REPO
```

**2. Upload sketch ke Arduino**

Buka `ldr_sensor/ldr_sensor.ino` di Arduino IDE, pilih **Tools -> Board** dan **Tools -> Port**, lalu klik **Upload**.

**3. Install dependensi Python**

```bash
pip install -r requirements.txt
```

**4. Atur port di `cerah.py`**

```python
PORT = "COM4"   # sesuaikan dengan port Arduino kamu
```

Cari port dengan perintah:

```bash
py -m serial.tools.list_ports
```

Di Linux/Mac biasanya `/dev/ttyUSB0` atau `/dev/ttyACM0`.

**5. Jalankan**

Tutup Serial Monitor dan Serial Plotter di Arduino IDE terlebih dahulu (port hanya bisa dipakai satu program), lalu:

```bash
python cerah.py
```

Tutup jendela grafik atau tekan `Ctrl+C` untuk berhenti. CSV dan PNG tersimpan di folder yang sama.

### Parameter yang bisa diubah

| Variabel | Default | Fungsi |
|----------|---------|--------|
| `PORT` | `COM4` | Port serial Arduino |
| `BAUD` | `115200` | Harus sama dengan `Serial.begin()` di sketch |
| `MAX_TITIK` | `300` | Jumlah titik yang disimpan di grafik |
| `JENDELA_DETIK` | `30` | Lebar jendela waktu pada grafik |

## Format Data

Arduino mengirim satu baris per pembacaan:

```
ADC:512,Intensitas:50
```

Contoh isi CSV:

```csv
waktu_detik,jam,ADC,Intensitas_persen
0.152,14:03:21.482,512,50
0.265,14:03:21.595,498,51
```

| Kolom | Arti |
|-------|------|
| `waktu_detik` | Detik sejak perekaman dimulai |
| `jam` | Jam saat data diterima |
| `ADC` | Nilai mentah sensor (0-1023) |
| `Intensitas_persen` | Intensitas cahaya, 100% = paling terang |

## Struktur Proyek

```
.
├── ldr_sensor/
│   └── ldr_sensor.ino    # Sketch Arduino
├── contoh/
│   └── grafik.png        # Screenshot untuk README
├── cerah.py              # Grafik live + perekam CSV
├── requirements.txt      # Dependensi Python
├── .gitignore
└── README.md
```

> Nama folder sketch harus sama dengan nama file `.ino` (aturan Arduino IDE).

## Menggunakan ESP32

Proyek ini ditulis untuk Arduino. Untuk ESP32, ubah:

**Sketch**

```cpp
const int PIN_AO = 34;               // GPIO ADC1, bukan A0

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);          // 0-4095
  analogSetAttenuation(ADC_11db);
}
// ganti map(adc, 0, 1023, ...) menjadi map(adc, 0, 4095, ...)
```

Hubungkan VCC modul ke **3.3V**, bukan 5V.

**Skrip Python**

```python
ax1.set_ylim(0, 4200)
ax1.set_ylabel("Nilai ADC (0-4095)")
```

Board dengan chip **CP2102** perlu driver CP210x (Silicon Labs); chip **CH340** perlu driver CH340.

## Pemecahan Masalah

| Masalah | Solusi |
|---------|--------|
| `Tidak bisa membuka COMx` | `PORT` salah, atau Serial Monitor Arduino IDE masih terbuka |
| Port tidak muncul | Ganti kabel USB (kabel data) dan install driver CP210x/CH340 |
| Grafik muncul tapi kosong | Sketch belum di-upload, atau baud rate tidak 115200 |
| Grafik terbalik (terang = turun) | Ubah `map(adc, 0, 1023, 100, 0)` menjadi `map(adc, 0, 1023, 0, 100)` |
| `ModuleNotFoundError: serial` | Install `pyserial`, bukan `serial` |
| `cerah py` / `run` tidak dikenali | Gunakan `python cerah.py` (pakai titik) |

## Screenshot

Simpan tangkapan layar grafik ke folder `contoh/` (misalnya `contoh/grafik.png`) lalu commit. Gambar akan tampil otomatis di bagian atas README.

## Kontribusi

Kontribusi sangat diterima.

1. **Fork** repository ini.
2. Buat branch baru: `git checkout -b fitur-baru`
3. Commit perubahan: `git commit -m "Tambah fitur X"`
4. Push: `git push origin fitur-baru`
5. Buka **Pull Request** dan jelaskan perubahanmu.

Ide pengembangan: kontrol LED/relay otomatis saat gelap, kirim data ke MQTT/ThingSpeak/Blynk, analisis dataset dengan pandas.

Menemukan bug atau punya saran? Buka tab **Issues**.

## Lisensi

Dirilis di bawah lisensi [MIT](LICENSE). Tambahkan file `LICENSE` lewat **Add file -> Create new file** di GitHub (tersedia template MIT).

## Penulis

- [@rinoekosaputro](https://github.com/rinoekosaputro)
- [@rendyadittama03](https://github.com/rendyadittama03)
