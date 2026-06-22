import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import os

def main():
    dataset_path = '../dataset/sensor_dataset.csv'
    output_header_path = '../main/model_thi.h'
    
    print("Membaca dataset dari:", dataset_path)
    if not os.path.exists(dataset_path):
        print("ERROR: File dataset tidak ditemukan!")
        return

    df = pd.read_csv(dataset_path)
    
    # Membersihkan data jika ada yang kosong (null)
    df = df.dropna(subset=['Temperature_C', 'Humidity_Percent', 'THI_Class'])
    
    # Pisahkan fitur dan target (Gunakan numpy eksplisit untuk menghindari error PyArrow/Pandas)
    X = df[['Temperature_C', 'Humidity_Percent']].to_numpy(dtype=float)
    y = df['THI_Class'].astype(str).to_numpy()
    
    # Train test split (hanya untuk memastikan akurasi ke pengguna)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("\nMelatih model Decision Tree...")
    # Kita menggunakan max_depth kecil agar kode C++ yang dihasilkan tidak terlalu gemuk,
    # namun cukup untuk memodelkan rumus linier sederhana dari THI.
    clf = DecisionTreeClassifier(max_depth=5, random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluasi
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Akurasi Model pada Test Set: {acc * 100:.2f}%\n")
    
    # Train pada seluruh dataset untuk hasil final
    clf.fit(X, y)
    
    print("Membuat kode C++ murni dari struktur pohon keputusan...")
    feature_names = ['Temperature_C', 'Humidity_Percent']
    class_names = clf.classes_
    
    # Fungsi rekursif untuk mengubah node menjadi sintaks IF-ELSE C++
    def export_tree_to_cpp(clf, feature_names, class_names):
        tree = clf.tree_
        def recurse(node, depth):
            indent = "  " * depth
            if tree.feature[node] != -2: # _tree.TREE_UNDEFINED
                name = feature_names[tree.feature[node]]
                threshold = tree.threshold[node]
                cpp_code = f"{indent}if ({name} <= {threshold:.4f}) {{\n"
                cpp_code += recurse(tree.children_left[node], depth + 1)
                cpp_code += f"{indent}}} else {{\n"
                cpp_code += recurse(tree.children_right[node], depth + 1)
                cpp_code += f"{indent}}}\n"
                return cpp_code
            else:
                value = tree.value[node][0]
                class_idx = np.argmax(value)
                class_name = class_names[class_idx]
                return f"{indent}return String(\"{class_name}\");\n"

        cpp_body = recurse(0, 1)
        
        h_code = f"""// =======================================================
// AUTO-GENERATED DECISION TREE CLASSIFIER FOR ESP32
// Features: {', '.join(feature_names)}
// Classes: {', '.join(class_names)}
// =======================================================

#ifndef MODEL_THI_H
#define MODEL_THI_H

#include <Arduino.h>

// Fungsi Prediksi Edge AI
String predict_thi(float Temperature_C, float Humidity_Percent) {{
{cpp_body}
  return String("Unknown");
}}

#endif // MODEL_THI_H
"""
        return h_code

    # Export ke file
    cpp_source = export_tree_to_cpp(clf, feature_names, class_names)
    
    with open(output_header_path, 'w') as f:
        f.write(cpp_source)
        
    print(f"SUKSES! File model telah diekspor ke: {output_header_path}")
    print("Sekarang ESP32 Anda memiliki otak Machine Learning sendiri!")

if __name__ == '__main__':
    main()
