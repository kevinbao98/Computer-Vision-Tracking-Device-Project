import cv2
import matplotlib.pyplot as plt

def record_video(camera_url):
    cap = cv2.VideoCapture(camera_url)
    if not cap.isOpened():
        print("Error: Could not open video stream.")
        exit()
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    fourcc = cv2.VideoWriter_fourcc(*'MP4V')
    video_file = cv2.VideoWriter('video_recording.mp4', fourcc, 30.0, (480, 320), True) # NOTE: Resolution is picked in the stream settings of the ESP32-CAM module. Adjust accordingly if needed.
    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)  # Flip the frame horizontally for a mirror effect
        if not ret:
            break
        height, width, _ = frame.shape
        screen_center_x = width // 2
        screen_center_y = height // 2

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            face_center = (x + w // 2, y + h // 2)
            cv2.circle(frame, face_center, 2, (0, 0, 255), -1)
        video_file.write(frame)
        cv2.imshow('Video', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    video_file.release()
    cv2.destroyAllWindows()
    
if __name__ == "__main__":
    esp32_cam_url = "http://192.168.0.135:81/stream"
    record_video(esp32_cam_url)