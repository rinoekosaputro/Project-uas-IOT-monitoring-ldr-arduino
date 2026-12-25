const int PIN_AO = A0;
const int JUMLAH_SAMPEL = 10;   // rata-rata beberapa pembacaan agar grafik lebih halus

void setup() {
  Serial.begin(115200);
}

void loop() {
  // Rata-rata beberapa sampel untuk mengurangi noise
  long total = 0;
  for (int i = 0; i < JUMLAH_SAMPEL; i++) {
    total += analogRead(PIN_AO);
    delay(2);
  }
  int adc = total / JUMLAH_SAMPEL;
  int persen = map(adc, 0, 1023, 100, 0);  // 100 = paling terang (untuk modul LDR)

  // Format "Label:Nilai" -> terbaca Serial Plotter Arduino IDE dan skrip Python
  Serial.print("ADC:");
  Serial.print(adc);
  Serial.print(",Intensitas:");
  Serial.println(persen);

  delay(100);
}
