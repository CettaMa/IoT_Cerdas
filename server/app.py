from flask import Flask, request, jsonify, render_template
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
import collections
import datetime
import csv
import io

app = Flask(__name__)

# Simpan histori data (1 menit = 30 titik data jika interval 2 detik)
MAX_HISTORY = 30
history = {
    'temperature': collections.deque(maxlen=MAX_HISTORY),
    'humidity': collections.deque(maxlen=MAX_HISTORY),
    'light': collections.deque(maxlen=MAX_HISTORY),
    'thi_class': 'Unknown' # Menyimpan klasifikasi terbaru
}

# Simpan semua data untuk keperluan Dataset/CSV tanpa batasan
dataset_records = []

def forecast_next_value(data_list, model_type='linear'):
    """
    Melakukan forecasting sederhana untuk 1 titik ke depan
    menggunakan model dari scikit-learn yang dipilih.
    """
    if len(data_list) < MAX_HISTORY:
        return None # Butuh 1 menit penuh (30 data) agar model belajar tren sebelum memprediksi
    
    # Siapkan data X (waktu/indeks) dan y (nilai sensor)
    X = np.arange(len(data_list)).reshape(-1, 1)
    y = np.array(data_list)
    
    # Pilih dan inisialisasi model
    if model_type == 'ridge':
        model = Ridge()
    elif model_type == 'tree':
        model = DecisionTreeRegressor(max_depth=3)
    else:
        model = LinearRegression()
        
    # Fit model
    model.fit(X, y)
    
    # Prediksi untuk titik selanjutnya (indeks = len(data_list))
    next_index = np.array([[len(data_list)]])
    prediction = model.predict(next_index)
    
    return float(prediction[0])

@app.route('/')
def index():
    # Menampilkan halaman dashboard web
    return render_template('index.html')

@app.route('/sensor', methods=['POST'])
def receive_sensor_data():
    """
    Endpoint ini akan dipanggil oleh ESP32 untuk mengirim data sensor.
    """
    data = request.json
    if not data:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
    temp = data.get('temperature')
    hum = data.get('humidity')
    light = data.get('light')
    thi_class = data.get('thi_class', 'Unknown')
    
    if temp is not None:
        history['temperature'].append(temp)
    if hum is not None:
        history['humidity'].append(hum)
    if light is not None:
        history['light'].append(light)
        
    history['thi_class'] = thi_class

    # Catat data secara permanen ke dalam dataset memori untuk diekspor
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    dataset_records.append({
        'timestamp': timestamp,
        'temperature': temp,
        'humidity': hum,
        'light': light,
        'thi_class': thi_class
    })
        
    return jsonify({'status': 'success', 'message': 'Data received'}), 200

@app.route('/api/data', methods=['GET'])
def get_data():
    """
    Endpoint ini dipanggil oleh AJAX di browser untuk mengambil data historis
    dan hasil forecasting.
    """
    model_type = request.args.get('model', 'linear')
    
    # Ambil data saat ini dalam bentuk list biasa
    current_temp = list(history['temperature'])
    current_hum = list(history['humidity'])
    current_light = list(history['light'])
    
    # Lakukan prediksi (jika data cukup)
    forecast_temp = forecast_next_value(current_temp, model_type)
    forecast_hum = forecast_next_value(current_hum, model_type)
    forecast_light = forecast_next_value(current_light, model_type)
    
    # Kirim ke frontend
    response = {
        'history': {
            'temperature': current_temp,
            'humidity': current_hum,
            'light': current_light
        },
        'forecast': {
            'temperature': forecast_temp,
            'humidity': forecast_hum,
            'light': forecast_light
        },
        'thi_class': history['thi_class']
    }
    return jsonify(response)

@app.route('/export_csv', methods=['GET'])
def export_csv():
    from flask import Response
    output = io.StringIO()
    writer = csv.writer(output)
    # Tulis header
    writer.writerow(['Timestamp', 'Temperature_C', 'Humidity_Percent', 'Light_Analog', 'THI_Class'])
    
    # Tulis baris dataset
    for row in dataset_records:
        writer.writerow([
            row['timestamp'], 
            row['temperature'], 
            row['humidity'], 
            row['light'], 
            row['thi_class']
        ])
        
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=sensor_dataset.csv"}
    )

if __name__ == '__main__':
    # Jalankan server di semua interface agar bisa diakses ESP32
    app.run(host='0.0.0.0', port=5000, debug=True)
