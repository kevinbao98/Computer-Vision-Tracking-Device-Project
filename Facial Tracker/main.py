import cv2
import pid_controller as pid
import wifi_servo_transmitter as transmitter
import pid_graph_plotter as pid_plotter
from concurrent.futures import ThreadPoolExecutor # Enables sending commands over WiFi with creating blocking lag
import matplotlib.pyplot as plt
import matplotlib.animation as animation

def face_tracker(camera_url):
    try: # Try statement used to run the face tracking loop and ensure resources are released properlyf
        cap = cv2.VideoCapture(camera_url)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
        
        while True:
            ret, frame = cap.read()
            if (ret):
                frame = cv2.flip(frame, 0)
                height, width, _ = frame.shape
                screen_center_x = width//2
                screen_center_y = height//2
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, scaleFactor = 1.1, minNeighbors=5, minSize=(30,30))

                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    face_center_x = x + (w // 2)
                    face_center_y = y + (h // 2)
                
                    cv2.circle(frame, (face_center_x, face_center_y), 5, (0, 0, 255), -1)
                    
                    error_x = face_center_x - screen_center_x
                    error_y = face_center_y - screen_center_y
                    
                    P_yaw, I_yaw, D_yaw = yaw_controller.update(error_x, error_y)
                    output = round(P_yaw + I_yaw + D_yaw, -1) # Round to the nearest 10th to prevent current_speed counter from shooting past target_speed in slew_rate logic
                    yaw_sender.send(output)
                    # print(f"Output: {output}, P: {round(P_yaw, -1)}, I: {round(I_yaw, -1)}, D: {round(D_yaw, -1)}") # Print the PID values for debugging
                    # pid_plots.update((round(P_yaw, -1), round(I_yaw, -1), round(D_yaw, -1))) # Update the latest PID values for the plotter
                    
                    cv2.putText(frame, f"Offset X: {error_x} Y {error_y}", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                
                    break # Tracking one face to prevent bbox from jumping
                cv2.imshow("Frame", frame)

            else:
                print("No frame found")
                break
            if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
    finally:
        yaw_sender.stop() # Stops background thread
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

    # --- Animation Setup ---
    fig, ax = plt.subplots()
    pid_plots = pid_plotter.Plotter(ax)
    ani = animation.FuncAnimation(fig, pid_plots.update, pid_plots.pid_data_generator, interval=50, blit=True, save_count=100)
    face_tracker(esp32_cam_url)
    # --- Save PID Values to Excel ---
    pid_plots.save_data("pid_values.xlsx") 