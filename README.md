# Facial Tracker

A Python and OpenCV face tracker that keeps a face horizontally centred in view. It reads video from an ESP32-CAM, detects a face, runs the horizontal offset through a PID controller, and sends the resulting speed command over WiFi to an ESP32 that drives a yaw servo.

> **Status:** work in progress. Yaw tracking is implemented.

## How it works

```mermaid
flowchart LR
    A[ESP32-CAM] -->|video stream| B[Face detection]
    B -->|horizontal offset| C[PID controller]
    C -->|speed 0-180| D[Background sender]
    D -->|TCP over WiFi| E[ESP32]
    E --> F[Yaw servo]
```

1. OpenCV reads a frame from the camera and flips it vertically.
2. A Haar cascade looks for profile faces. Only the first detection is tracked.
3. The error is the distance in pixels from the centre of the frame to the centre of the face.
4. The PID controller turns the horizontal error into a speed command, rounded to the nearest 10.
5. A background thread sends the command, so a slow network doesn't hold up the video. Only the newest command is kept, and older unsent ones are dropped.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Entry point: video capture, face detection and the control loop |
| `pid_controller.py` | PID controller for the yaw axis |
| `wifi_servo_transmitter.py` | TCP client and background sender for servo commands |
| `pid_graph_plotter.py` | PID plotting and Excel export (in progress) |

## Requirements

**Hardware**

- ESP32-CAM serving a video stream (Link: https://www.amazon.com/dp/B0CJJJ7BCY?ref_=ppx_hzsearch_conn_dt_b_fed_asin_title_6)
- ESP32 running a TCP server that accepts the [commands below](#servo-command-protocol) (Link: https://www.amazon.com/dp/B0CNYK7WT2?ref_=ppx_hzsearch_conn_dt_b_fed_asin_title_6)
- Servo for the yaw axis that takes speed commands, such as a continuous rotation servo (Link: https://www.amazon.com/dp/B08743N181?ref_=ppx_hzsearch_conn_dt_b_fed_asin_title_1)
- Computer on the same network as both boards, with a desktop display

**Software**

- Python 3
- `opencv-python`, `matplotlib`, `numpy`, `pandas`, `openpyxl`, `pyautogui`

## Installation

```bash
git clone <your-repo-url>
cd <your-repo-folder>
pip install opencv-python matplotlib numpy pandas openpyxl pyautogui
```

## Configuration

Edit these values at the bottom of `main.py` to match your setup:

| Setting | Current value | Description |
| --- | --- | --- |
| `ServoWiFiClient(ip, port)` | `192.168.0.196`, `8080` | Address of the ESP32 driving the servo |
| `esp32_cam_url` | `http://192.168.0.135:81/stream` | ESP32-CAM stream URL |
| `Kp`, `Ki`, `Kd` | `0.9`, `0.0`, `0.0` | PID gains (currently proportional only) |

## Usage

Power on both boards, then run:

```bash
python main.py
```

A window shows the video with a box around the tracked face and its offset from the centre. Click the video window and press `q` to quit.

### Testing the servo on its own

You can send speeds by hand without the camera. Set the IP address at the bottom of `wifi_servo_transmitter.py` first, because it is separate from the one in `main.py`.

```bash
python wifi_servo_transmitter.py
```

Enter a number from 0 to 180 at the prompt.

## Servo command protocol

Each command opens a new TCP connection, sends one whole number as UTF-8 text followed by a newline, and closes the connection. For example:

```text
120\n
```

| Value | Meaning |
| --- | --- |
| `90` | Neutral (stop) |
| Below `90` | Turn one way, faster towards `0` |
| Above `90` | Turn the other way, faster towards `180` |

Values are limited to 0-180 before sending. A face to the right of the frame centre gives a value above 90. Which way the servo then turns depends on its wiring and mounting.

## Tuning

The output is `90 + Kp × error + Ki × sum of errors + Kd × change in error`.

- Start with `Kp` alone. Raise it for a faster response, and lower it if the servo overshoots or oscillates.
- Add a little `Kd` to damp overshoot.
- Add `Ki` last, and only if the face settles consistently off-centre.

At `Kp = 0.9`, the command reaches full speed at an offset of about 100 pixels. `Ki` and `Kd` work per frame rather than per second, so their effect changes with frame rate.

## Known limitations

- **No stop command:** nothing is sent when the face is lost or the program exits. Unless the firmware has its own timeout, the servo may keep turning at its last speed.
- **Profile faces only:** the current cascade is trained on side-on faces, so front-facing detection is unreliable. OpenCV's `haarcascade_frontalface_default.xml` is the frontal alternative.
- **Yaw only:** the vertical offset is calculated and displayed but not used for control.
- **Plotting not connected:** the live plot is never shown and PID values aren't passed to it. `pid_values.xlsx` is written on exit but contains only a starting row of zeros.
- **No network timeout:** an unreachable ESP32 can stall the background sender, although the video keeps running.

## Roadmap

- [ ] Show the video and live PID plot together in one GUI
- [ ] Record real PID values to Excel
- [ ] Stop the servo when no face is detected and on exit
- [ ] Add pitch control
