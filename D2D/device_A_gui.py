import tkinter as tk
from tkinter import filedialog
import socket
import struct
import threading
import time

selected_images = []
client = None


# ---------------- LOG ----------------
def log(msg):
    log_box.config(state="normal")
    log_box.insert(tk.END, msg + "\n")
    log_box.config(state="disabled")
    log_box.see(tk.END)


# ---------------- LISTENER ----------------
def listen(sock):
    while True:
        try:
            data = sock.recv(1024).decode()

            if not data:
                break

            if "ACK" in data:
                status_label.config(text="✔ Delivered", fg="green")
                log("Delivered to B")

            if "AUTH||GRANTED" in data:
                status_label.config(text="🔥 AUTH GRANTED", fg="lime")
                log("AUTH SUCCESS")

            if "AUTH||DENIED" in data:
                status_label.config(text="❌ AUTH DENIED", fg="red")
                log("AUTH FAILED")

        except:
            break


# ---------------- CHOOSE IMAGES ----------------
def choose_images():
    global selected_images
    selected_images = filedialog.askopenfilenames(
        filetypes=[("Images", "*.jpg *.png *.jpeg")]
    )
    img_label.config(text=f"{len(selected_images)} images selected")
    log(f"{len(selected_images)} images selected")


# ---------------- SEND ----------------
def send():
    global client

    msg = entry.get("1.0", "end").strip()

    if not msg:
        log("Message empty ❌")
        return

    if len(selected_images) < 3:
        log("Need at least 3 images ❌")
        return

    try:
        client = socket.socket()
        client.connect(("127.0.0.1", 9999))

        time.sleep(0.2)  # مهم للاستقرار

        log("Connected to B")

        threading.Thread(target=listen, args=(client,), daemon=True).start()

        # ---------------- MESSAGE ----------------
        msg_bytes = msg.encode()
        client.send(struct.pack("I", len(msg_bytes)))
        client.send(msg_bytes)

        time.sleep(0.05)

        # ---------------- IMAGE COUNT ----------------
        client.send(struct.pack("I", len(selected_images)))

        # ---------------- IMAGES ----------------
        for i, path in enumerate(selected_images):
            with open(path, "rb") as f:
                img = f.read()

            client.send(struct.pack("I", len(img)))
            time.sleep(0.02)
            client.send(img)

            log(f"Sent image {i+1}")

    except Exception as e:
        log(f"Error: {e}")


# ---------------- UI ----------------
root = tk.Tk()
root.title("Secure Sender")
root.geometry("500x600")
root.configure(bg="#0a0a0a")

# TITLE
tk.Label(root,
         text="🔐 SECURE BIO MESSAGING",
         fg="#00e5ff",
         bg="#0a0a0a",
         font=("Consolas", 18, "bold")).pack(pady=15)

# MESSAGE BOX
entry = tk.Text(root,
                height=4,
                bg="#121212",
                fg="white",
                insertbackground="white",
                font=("Consolas", 12),
                bd=0)
entry.pack(padx=15, pady=10, fill="x")

# BUTTON FRAME
btn_frame = tk.Frame(root, bg="#0a0a0a")
btn_frame.pack(pady=10)

tk.Button(btn_frame,
          text="📁 Select Images",
          command=choose_images,
          bg="#1f1f1f",
          fg="white",
          activebackground="#333",
          bd=0,
          padx=12,
          pady=6,
          cursor="hand2").grid(row=0, column=0, padx=10)

tk.Button(btn_frame,
          text="🚀 Send Secure",
          command=send,
          bg="#00bcd4",
          fg="black",
          activebackground="#00e5ff",
          bd=0,
          padx=15,
          pady=8,
          cursor="hand2").grid(row=0, column=1, padx=10)

# INFO
img_label = tk.Label(root,
                     text="No images selected",
                     fg="#888",
                     bg="#0a0a0a",
                     font=("Consolas", 10))
img_label.pack()

status_label = tk.Label(root,
                        text="● Idle",
                        fg="#ffaa00",
                        bg="#0a0a0a",
                        font=("Consolas", 11, "bold"))
status_label.pack(pady=10)

# LOG
log_box = tk.Text(root,
                  height=18,
                  bg="#050505",
                  fg="#00ff88",
                  insertbackground="white",
                  font=("Consolas", 10),
                  bd=0)
log_box.pack(padx=15, pady=10, fill="both", expand=True)

root.mainloop()