import csv, os, sys, time
from datetime import datetime
import cv2, serial
from ultralytics import YOLO

PORT, BAUD, CAMERA, CONF = "COM3", 115200, 2, 0.5
LOG_PATH = "results/log_uji.csv"

ALIAS = {"botol": "bottle", "buku": "book", "hp": "cell phone", "kosong": "none"}
KONDISI = sys.argv[1] if len(sys.argv) > 1 else "terang"
EXPECTED = ALIAS.get(sys.argv[2], "none") if len(sys.argv) > 2 else "none"

# Urutan = prioritas: (kelas, perintah, nama aksi)
RULES = [("cell phone", b"0", "STOP"),
         ("book", b"2", "TURN_LEFT"),
         ("bottle", b"3", "TURN_RIGHT")]

os.makedirs("results", exist_ok=True)
baru = not os.path.exists(LOG_PATH)
f = open(LOG_PATH, "a", newline="")
log = csv.writer(f)
if baru:
    log.writerow(["timestamp", "kondisi", "expected", "detected",
                  "confidence", "action", "benar", "inference_ms"])

ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)  # tunggu ESP32 reset
model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(CAMERA, cv2.CAP_DSHOW)

terakhir, t_log = None, 0.0
try:
    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            cmd, detected, conf, action, ms, view = b"0", "none", 0.0, "STOP_CAMERA_FAIL", 0, None
        else:
            t0 = time.time()
            hasil = model(frame, verbose=False)[0]
            ms = (time.time() - t0) * 1000
            ada = {}
            for k in hasil.boxes:
                c = float(k.conf)
                if c > CONF:
                    n = model.names[int(k.cls)]
                    ada[n] = max(c, ada.get(n, 0.0))

            cmd, detected, conf, action = b"1", "none", 0.0, "FORWARD"
            for nama, perintah, aksi in RULES:
                if nama in ada:
                    cmd, detected, conf, action = perintah, nama, ada[nama], aksi
                    break
            view = hasil.plot()

        if cmd != terakhir:
            ser.write(cmd)
            print(f"[{action}] {detected} {conf:.2f}")
            terakhir = cmd

        if time.time() - t_log >= 1.0:   # 1 baris log per detik
            log.writerow([datetime.now().isoformat(timespec="milliseconds"),
                          KONDISI, EXPECTED, detected, round(conf, 2), action,
                          int(detected == EXPECTED), round(ms, 1)])
            f.flush()
            t_log = time.time()

        if view is not None:
            cv2.imshow("Robot Controller", view)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    ser.write(b"0")  # selalu berhenti saat keluar
    ser.close()
    cap.release()
    f.close()
    cv2.destroyAllWindows()