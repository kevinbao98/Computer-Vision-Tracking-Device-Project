import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import time

tdata = [0]
xdata = [0]
ydata = [0]
error_x_data = [0]
error_y_data = [0]

def save_data_to_excel(tdata, xdata, ydata, error_x, error_y, filename="face_tracking_data.xlsx"):
    data = {
        "Time (s)": tdata,
        "Face X Position (pixels)": xdata,
        "Face Y Position (pixels)": ydata,
        "Error X (pixels)": error_x,
        "Error Y (pixels)": error_y
    }
    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)
    print(f"Data saved to {filename}")

def record_video(camera_url):
    start_time = time.perf_counter()
    cap = cv2.VideoCapture(camera_url)
    if not cap.isOpened():
        print("Error: Could not open video stream.")
        exit()
    
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    fourcc = cv2.VideoWriter_fourcc(*'MP4V')
    video_file = cv2.VideoWriter('video_recording.mp4', fourcc, 30.0, (320, 240), True) # WARNING: Resolution is picked in the stream settings of the ESP32-CAM module. Adjust accordingly if needed.
    
    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 0)
        if not ret:
            break
        height, width, _ = frame.shape
        screen_center_x = width // 2
        screen_center_y = height // 2
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        tdata.append(time.perf_counter() - start_time)
        cv2.putText(frame, f"time: {tdata[-1]:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            face_center = (x + w // 2, y + h // 2)
            xdata.append(face_center[0])
            ydata.append(face_center[1])
            error_x = screen_center_x - face_center[0]
            error_y = screen_center_y - face_center[1]
            error_x_data.append(error_x) # Error: Save only the last error value.
            error_y_data.append(error_y)
            # print(f"tdata: {tdata[-1]:.4f}, error_x: {error_x_data[-1]}, error_y: {error_y_data[-1]}") 
            cv2.circle(frame, face_center, 2, (0, 0, 255), -1)
        
        video_file.write(frame)
        cv2.imshow('Video', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            save_data_to_excel(tdata, xdata, ydata, error_x_data, error_y_data)
            break
    
    cap.release()
    video_file.release()
    cv2.destroyAllWindows()
    
if __name__ == "__main__":
    esp32_cam_url = "http://192.168.0.135:81/stream"
    record_video(esp32_cam_url)