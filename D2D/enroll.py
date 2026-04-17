import cv2
import os

os.makedirs("dataset", exist_ok=True)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

count = 0

print("Press SPACE to capture")

while True:
    ret, frame = cap.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x,y,w,h) in faces:
        face = gray[y:y+h, x:x+w]
        cv2.imshow("Face", face)

    cv2.imshow("Camera", frame)

    key = cv2.waitKey(1)

    if key == 32:
        count += 1
        cv2.imwrite(f"dataset/{count}.jpg", face)
        print("Saved", count)

    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()