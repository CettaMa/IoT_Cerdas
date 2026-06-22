// =======================================================
// AUTO-GENERATED DECISION TREE CLASSIFIER FOR ESP32
// Features: Temperature_C, Humidity_Percent
// Classes: Bahaya, Kurang Nyaman, Sangat Bahaya
// =======================================================

#ifndef MODEL_THI_H
#define MODEL_THI_H

#include <Arduino.h>

// Fungsi Prediksi Edge AI
String predict_thi(float Temperature_C, float Humidity_Percent) {
  if (Humidity_Percent <= 73.3500) {
    if (Temperature_C <= 28.4500) {
      if (Humidity_Percent <= 70.4500) {
        if (Humidity_Percent <= 67.7000) {
          return String("Kurang Nyaman");
        } else {
          if (Humidity_Percent <= 68.0000) {
            return String("Bahaya");
          } else {
            return String("Kurang Nyaman");
          }
        }
      } else {
        if (Temperature_C <= 27.7000) {
          return String("Kurang Nyaman");
        } else {
          return String("Bahaya");
        }
      }
    } else {
      return String("Bahaya");
    }
  } else {
    if (Temperature_C <= 31.0500) {
      if (Temperature_C <= 26.9500) {
        return String("Kurang Nyaman");
      } else {
        if (Temperature_C <= 27.1500) {
          if (Humidity_Percent <= 79.2500) {
            return String("Kurang Nyaman");
          } else {
            return String("Bahaya");
          }
        } else {
          return String("Bahaya");
        }
      }
    } else {
      return String("Sangat Bahaya");
    }
  }

  return String("Unknown");
}

#endif // MODEL_THI_H
