/*
 * ESP32 Room Monitoring System - Client Mode
 * 
 * Hardware Wiring Guide:
 * 1. DHT22 Sensor (Temperature & Humidity):
 *    - VCC to ESP32 3.3V
 *    - GND to ESP32 GND
 *    - DATA to ESP32 GPIO 4 (D4)
 * 
 * 2. LDR Sensor Module (MDL-07) - Analog Output:
 *    - VCC to ESP32 3.3V
 *    - GND to ESP32 GND
 *    - AO (Analog Out) to ESP32 GPIO 34 (D34)
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>
#include "model_thi.h" // Otak Machine Learning Klasifikasi

// --- Configuration ---

// DHT22 settings
#define DHTPIN 4      
#define DHTTYPE DHT22 
DHT dht(DHTPIN, DHTTYPE); 

// LDR settings
#define LDRPIN 34     

// Network settings (Station Mode)
const char* ssid = "ichi";
const char* password = "cettama1";

// URL Server Laptop Anda (Ganti dengan IP Laptop Anda)
const char* serverName = "http://10.229.44.34:5000/sensor";

unsigned long lastTime = 0;
// Set timer ke 2 detik
unsigned long timerDelay = 2000;

void setup() {
  Serial.begin(115200);
  delay(100);

  Serial.println("\n\n--- Sistem Pengirim Data Sensor ESP32 ---");

  dht.begin(); 
  pinMode(LDRPIN, INPUT);

  WiFi.mode(WIFI_STA);
  Serial.print("Menghubungkan ke Wi-Fi: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\nBerhasil terhubung ke Wi-Fi!");
  Serial.print("Alamat IP ESP32: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  if ((millis() - lastTime) > timerDelay) {
    if(WiFi.status()== WL_CONNECTED){
      HTTPClient http;
      
      http.begin(serverName);
      http.addHeader("Content-Type", "application/json");
      
      // Baca data asli dari sensor
      float t = dht.readTemperature();
      float h = dht.readHumidity();
      int ldrValue = analogRead(LDRPIN);

      if (isnan(h) || isnan(t)) {
        Serial.println("Peringatan: Gagal membaca dari sensor DHT22!");
      }

      // Lakukan Klasifikasi (Edge Computing dengan Machine Learning)
      String thiClass = predict_thi(t, h);

      // Membuat payload JSON
      String jsonPayload = "{";
      jsonPayload += "\"temperature\":" + (isnan(t) ? "null" : String(t)) + ",";
      jsonPayload += "\"humidity\":" + (isnan(h) ? "null" : String(h)) + ",";
      jsonPayload += "\"light\":" + String(ldrValue) + ",";
      jsonPayload += "\"thi_class\":\"" + thiClass + "\"";
      jsonPayload += "}";
      
      Serial.print("Mengirim data: ");
      Serial.println(jsonPayload);

      // Melakukan POST request
      int httpResponseCode = http.POST(jsonPayload);
      
      Serial.print("HTTP Response code: ");
      Serial.println(httpResponseCode);
      if (httpResponseCode > 0) {
          String payload = http.getString();
          Serial.println(payload);
      }
      
      http.end();
    }
    else {
      Serial.println("Koneksi Wi-Fi Terputus");
    }
    lastTime = millis();
  }
}
