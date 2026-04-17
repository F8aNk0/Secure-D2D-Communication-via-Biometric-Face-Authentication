import tkinter as tk
import socket
import threading
import cv2
import numpy as np
import struct

received_images = []
message = ""
last_conn = None


# ---------------- SAFE RECV ----------------
def recvall(conn, size):
    data = b""
    while len(data) < size:
        packet = conn.recv(size - len(data))
        if not packet:
            return None
        data += packet
    return data


# ---------------- LOG ----------------
def log(msg):
    log_box.config(state="normal")
    log_box.insert(tk.END, msg + "\n")
    log_box.config(state="disabled")
    log_box.see(tk.END)


# ---------------- SERVER ----------------
def start_server():
    def run():
        global received_images, message, last_conn

        server = socket.socket()
        server.bind(("127.0.0.1", 9999))
        server.listen(1)

        log("Waiting for A...")

        conn, addr = server.accept()
        last_conn = conn

        log(f"A connected: {addr}")

        try:
            # ---------------- MESSAGE ----------------
            msg_len_bytes = recvall(conn, 4)
            if not msg_len_bytes:
                log("Failed msg len")
                return

            msg_len = struct.unpack("I", msg_len_bytes)[0]

            msg_bytes = recvall(conn, msg_len)
            if not msg_bytes:
                log("Failed msg")
                return

            message = msg_bytes.decode()
            log("Encrypted message received")

            # ---------------- IMAGES ----------------
            num_images = struct.unpack("I", recvall(conn, 4))[0]

            received_images = []

            for i in range(num_images):
                size = struct.unpack("I", recvall(conn, 4))[0]
                img = recvall(conn, size)

                path = f"temp_{i}.jpg"
                with open(path, "wb") as f:
                    f.write(img)

                received_images.append(path)

            log("All data received")

            conn.send("ACK||OK".encode())

        except Exception as e:
            log(f"Error: {e}")


    threading.Thread(target=run, daemon=True).start()


# ---------------- TRAIN ----------------
def train_model():
    face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    faces = []

    for p in received_images:
        img = cv2.imread(p, 0)
        if img is None:
            continue

        det = face.detectMultiScale(img, 1.3, 5)

        if len(det):
            for (x,y,w,h) in det:
                faces.append(cv2.resize(img[y:y+h, x:x+w], (200,200)))
        else:
            faces.append(cv2.resize(img, (200,200)))

    model = cv2.face.LBPHFaceRecognizer_create()
    model.train(faces, np.array([1]*len(faces)))

    return model


# ---------------- AUTH ----------------
def authenticate():
    global last_conn

    model = train_model()
    cam = cv2.VideoCapture(0)

    face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    success = 0
    log("Authenticating...")

    while True:
        _, frame = cam.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face.detectMultiScale(gray, 1.3, 5)

        for (x,y,w,h) in faces:
            crop = cv2.resize(gray[y:y+h, x:x+w], (200,200))
            _, conf = model.predict(crop)

            if conf < 50:
                success += 1

        if success >= 3:
            cam.release()
            cv2.destroyAllWindows()

            log("ACCESS GRANTED")

            try:
                last_conn.send("AUTH||GRANTED".encode())
            except:
                pass

            msg_box.insert(tk.END, message)
            return

        cv2.imshow("Auth", frame)

        if cv2.waitKey(1) == 27:
            break

    cam.release()
    cv2.destroyAllWindows()

    log("ACCESS DENIED")

    try:
        last_conn.send("AUTH||DENIED".encode())
    except:
        pass


# ---------------- UI ----------------
root = tk.Tk()
root.title("Security Core")
root.geometry("600x650")
root.configure(bg="#050505")

tk.Label(root,
         text="🛡 SECURITY CORE",
         fg="#00e5ff",
         bg="#050505",
         font=("Consolas", 18, "bold")).pack(pady=15)

btn_frame = tk.Frame(root, bg="#050505")
btn_frame.pack(pady=10)

tk.Button(btn_frame,
          text="🟢 Start Server",
          command=start_server,
          bg="#00c853",
          fg="black",
          bd=0,
          padx=15,
          pady=8).grid(row=0, column=0, padx=10)

tk.Button(btn_frame,
          text="🔍 Authenticate",
          command=authenticate,
          bg="#d50000",
          fg="white",
          bd=0,
          padx=15,
          pady=8).grid(row=0, column=1, padx=10)

msg_box = tk.Text(root,
                  height=5,
                  bg="#111",
                  fg="#00e5ff",
                  font=("Consolas", 11),
                  bd=0)
msg_box.pack(padx=15, pady=10, fill="x")

log_box = tk.Text(root,
                  height=20,
                  bg="#000",
                  fg="#00ff88",
                  font=("Consolas", 10),
                  bd=0)
log_box.pack(padx=15, pady=10, fill="both", expand=True)

root.mainloop()