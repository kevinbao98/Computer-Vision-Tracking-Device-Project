import socket
import time
import threading

class ServoWiFiClient:

    def __init__(self, ip, port = 8080):
        self.ip = ip
        self.port = port

    def send_speed(self, speed_command:int):
        speed_command = max(0, min(180, int(speed_command))) # max(0, ...) sets lower limit, min(180, ...) set upper limit, int(angle) makes angles whole numbers
        message = f"{speed_command}\n"
        # print(f"------> Sent speed command {message}")
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                # s.settimeout(1.0)
                s.connect((self.ip, self.port))     # Connecting to ESP32
                s.sendall(message.encode("utf-8"))  # Sending data
                # print(f"Message sent to ESP32 Yaw = {message}")
                # print(f"<------ {message.strip()} was successfully sent!")
        except Exception as e:
            print(f"Failed to send command {message} to {self.ip} to {self.port} -> {e}")
            return False

class LatestValueSender:
    '''
    - Send servo commands from background thread so the camera loop never waits on the network. 
    - Only the newest command is kept. If ESP32 is slow, old commands get dropped
    '''
    def __init__(self, client):
        self.client = client # Gets IP Address of ESP32 WiFi Client
        self._latest = None # Stores the latest servo commands rather the next queued command
        self._running = True # This flag is used to control the running state of the background thread
        self._cond = threading.Condition() # Signal sent to tell waiting thread to wake up because there is new work
        self._thread = threading.Thread(target=self._run, daemon=True)  # This is the background thread that will handle sending the latest value to the ESP32
        self._thread.start()  # This starts the background thread, which will run the _run method in a loop until self._running is set to False

    def send(self, value):
        '''Non-blocking: just stores the value and wakes the worker.'''
        with self._cond:
            self._latest = value
            self._cond.notify()  # Wakes the thread sleeping in .wait()

    def _run(self):
        while True:
            with self._cond:
                while self._latest is None and self._running:
                    self._cond.wait()
                if not self._running:
                    return
                value = self._latest
                self._latest = None
            self.client.send_speed(value) # Blocking network call happens here, off the main thread

    def stop(self):
        with self._cond:
            self._running = False
            self._cond.notify()
    
if __name__ == "__main__":
    servo_client =  ServoWiFiClient
    servo_client.ip = "192.168.0.242"
    servo_client.port = 8080

    while True:
        try:
            speed_command = input("Enter servo speed: ")
            servo_client.send_speed(servo_client, speed_command)
        except Exception as e:
            print(f"Error occured in command transmitter: {e}") 
            break