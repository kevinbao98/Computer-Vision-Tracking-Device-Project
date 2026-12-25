import cv2
import pid_controller as pid
import wifi_servo_transmitter as transmitter
import pid_graph_plotter as pid_plotter
# from concurrent.futures import ThreadPoolExecutor # Enables sending commands over WiFi with creating blocking lag
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import time
import data_saver
from datetime import datetime

# Time, Position, and Error data lists for plotting
tdata = [0]
xdata = [0]
ydata = [0]
Pdata = [0]
Idata = [0]
Ddata = [0]
error_x_data = [0]
error_y_data = [0]
output_data = [0]

def face_tracker(camera_url):

    start_time = time.perf_counter()
    cap = cv2.VideoCapture(camera_url)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")

    fourcc = cv2.VideoWriter_fourcc(*'MP4V') # Format to save the video in
    saved_video_file = cv2.VideoWriter(f'video_recording_{datetime.now().strftime("%Y%m%d_%H%M%S")}.mp4', fourcc, 30.0, (320, 240), True) # WARNING: Resolution is picked based on what is set in the ESP-32 CAM live stream settings.
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("No frame found")
            break
        frame = cv2.flip(frame, 0)
        height, width, _ = frame.shape
        screen_center_x = width//2
        screen_center_y = height//2
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor = 1.1, minNeighbors=5, minSize=(30,30))
       
        tdata.append(time.perf_counter() - start_time)
        
        cv2.putText(frame, f"time: {tdata[-1]:.2f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        if len(faces) == 0:
            xdata.append(" ")
            ydata.append(" ")
            Pdata.append(" ")
            Idata.append(" ")
            Ddata.append(" ")
            error_x_data.append(" ")
            error_y_data.append(" ")
            output_data.append(" ")
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            face_center_x = x + (w // 2)
            face_center_y = y + (h // 2)
            xdata.append(face_center_x)
            ydata.append(face_center_y)
            cv2.circle(frame, (face_center_x, face_center_y), 5, (0, 0, 255), -1)
            
            error_x = face_center_x - screen_center_x
            error_y = face_center_y - screen_center_y
            error_x_data.append(error_x)
            error_y_data.append(error_y)
            P_yaw, I_yaw, D_yaw = yaw_controller.update(error_x, error_y)
            Pdata.append(P_yaw)
            Idata.append(I_yaw)
            Ddata.append(D_yaw)
            output = round(P_yaw + I_yaw + D_yaw, -1) # Round to the nearest 10th to prevent current_speed counter from shooting past target_speed in slew_rate logic
            output_data.append(output)
            yaw_sender.send(output)
            print(f"Output: {output}, P: {round(P_yaw, -1)}, I: {round(I_yaw, -1)}, D: {round(D_yaw, -1)}") # Print the PID values for debugging
            
            cv2.putText(frame, f"Offset X: {error_x} Y {error_y}", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
            # break # Tracking one face to prevent bbox from jumping

        saved_video_file.write(frame) # Save the frame to the video file
        cv2.imshow("Frame", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            data_saver.save_data_to_csv(tdata, xdata, ydata, Pdata, Idata, Ddata, error_x_data, error_y_data, output_data) # Save data to CSV when 'q' is pressed
            break

    yaw_sender.stop() # Stops background thread
    saved_video_file.release() # Release the video file resource
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # --- ESP32 WiFi Client Setup ---
    yaw_esp32_client = transmitter.ServoWiFiClient('192.168.0.196', 8080)
    yaw_sender = transmitter.LatestValueSender(yaw_esp32_client)

    # --- PID Controller Setup ---
    Kp = 0.9
    Ki = 0.0
    Kd = 0.0
    yaw_controller = pid.PIDController(Kp, Ki, Kd)

    esp32_cam_url = "http://192.168.0.135:81/stream"

    face_tracker(esp32_cam_url)

    # --- Save PID Values to Excel ---
    # pid_plots.save_data("pid_values.xlsx") 