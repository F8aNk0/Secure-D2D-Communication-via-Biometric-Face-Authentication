import cv2
import os
import numpy as np

path = "dataset"
images = []
labels = []

for file in os.listdir(path):
    img = cv2.imread(f"{path}/{file}", 0)
    images.append(img)
    labels.append(1)

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(images, np.array(labels))

os.makedirs("models", exist_ok=True)
recognizer.save("models/model_B.yml")

print("Model trained ✅")