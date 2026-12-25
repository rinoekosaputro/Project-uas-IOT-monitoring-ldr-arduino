"""Grafik live + perekam data sensor LDR (Arduino).

Instal sekali:   pip install pyserial matplotlib
Jalankan:        python grafik_sensor.py
Syarat:          tutup Serial Monitor / Serial Plotter di Arduino IDE
                 (port COM hanya bisa dipakai satu program).
Hentikan:        tutup jendela grafik atau tekan Ctrl+C.
Hasil:           data_sensor_<waktu>.csv dan grafik_sensor_<waktu>.png
"""
import csv
import re
import sys
import time
from collections import deque
from datetime import datetime

import matplotlib.pyplot as plt
import serial
from matplotlib.animation import FuncAnimation

PORT = "COM4"        # sesuaikan dengan port Arduino (Tools -> Port)
BAUD = 115200        # harus sama dengan Serial.begin() di sketch
MAX_TITIK = 300      # jumlah titik yang tampil di layar
JENDELA_DETIK = 30   # lebar jendela waktu pada grafik

POLA = re.compile(r"ADC:(\d+),Intensitas:(\d+)")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
nama_csv = f"data_sensor_{stamp}.csv"
nama_png = f"grafik_sensor_{stamp}.png"

try:
    ser = serial.Serial(PORT, BAUD, timeout=0.05)
except serial.SerialException as e:
    sys.exit(f"Tidak bisa membuka {PORT}: {e}\n"
             "Pastikan Serial Monitor Arduino IDE sudah ditutup.")

time.sleep(2)              # Arduino Uno/Nano reset saat port dibuka
ser.reset_input_buffer()

t0 = time.time()
waktu = deque(maxlen=MAX_TITIK)
adc_data = deque(maxlen=MAX_TITIK)
int_data = deque(maxlen=MAX_TITIK)

f_csv = open(nama_csv, "w", newline="")
tulis = csv.writer(f_csv)
tulis.writerow(["waktu_detik", "jam", "ADC", "Intensitas_persen"])

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6))
(garis_adc,) = ax1.plot([], [], color="tab:blue", lw=1.5)
(garis_int,) = ax2.plot([], [], color="tab:orange", lw=1.5)
ax1.set_ylabel("Nilai ADC (0-1023)")
ax1.set_ylim(0, 1100)
ax2.set_ylabel("Intensitas cahaya (%)")
ax2.set_ylim(-5, 105)
ax2.set_xlabel("Waktu (detik)")
for ax in (ax1, ax2):
    ax.grid(True, alpha=0.3)
fig.suptitle("Sensor LDR - Arduino (A0)")


def baca_baris():
    """Ambil semua baris yang sudah masuk, simpan ke memori dan CSV."""
    while ser.in_waiting:
        baris = ser.readline().decode(errors="ignore").strip()
        m = POLA.search(baris)
        if not m:
            continue
        adc, persen = int(m.group(1)), int(m.group(2))
        t = time.time() - t0
        waktu.append(t)
        adc_data.append(adc)
        int_data.append(persen)
        tulis.writerow([f"{t:.3f}", datetime.now().strftime("%H:%M:%S.%f")[:-3],
                        adc, persen])
        f_csv.flush()      # langsung tersimpan, aman kalau program mati mendadak


def update(_):
    baca_baris()
    if waktu:
        garis_adc.set_data(waktu, adc_data)
        garis_int.set_data(waktu, int_data)
        ax1.set_xlim(max(0, waktu[-1] - JENDELA_DETIK), waktu[-1] + 1)
        ax1.set_title(f"ADC: {adc_data[-1]}   |   Intensitas: {int_data[-1]}%",
                      fontsize=10)
    return garis_adc, garis_int


anim = FuncAnimation(fig, update, interval=100, cache_frame_data=False)

try:
    plt.tight_layout()
    plt.show()
except KeyboardInterrupt:
    pass
finally:
    fig.savefig(nama_png, dpi=150)
    f_csv.close()
    ser.close()
    print(f"Tersimpan: {nama_csv} dan {nama_png}")