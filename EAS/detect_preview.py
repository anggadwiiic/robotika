from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(2, cv2.CAP_DSHOW)  # index 2 = webcam Anda

if not cap.isOpened():
    print("Kamera tidak bisa dibuka.")
    exit()

while True:
    ok, frame = cap.read()
    if not ok or frame is None:
        continue

    hasil = model(frame, verbose=False)[0]

    terdeteksi = set()
    for kotak in hasil.boxes:
        if float(kotak.conf) > 0.5:
            terdeteksi.add(model.names[int(kotak.cls)])

    # Aturan yang sama dengan kendali_robot.py (tanpa mengirim ke robot)
    if "cell phone" in terdeteksi:
        aksi = "0 - BERHENTI"
    elif "book" in terdeteksi:
        aksi = "2 - KIRI"
    elif "bottle" in terdeteksi:
        aksi = "3 - KANAN"
    else:
        aksi = "1 - JALAN"

    gambar = hasil[0].plot() if isinstance(hasil, list) else hasil.plot()
    cv2.putText(gambar, "Perintah: " + aksi, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imshow("Tes Deteksi", gambar)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()