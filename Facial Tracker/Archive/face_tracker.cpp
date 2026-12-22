#include <opencv2/opencv.hpp>
#include <opencv2/video/tracking.hpp>
#include <opencv2/dnn.hpp>
#include <iostream>

int main() {
    // 1. Initialize Webcam
    cv::VideoCapture cap(0);
   
    // 2. Load YuNet Face Detector
    // Download face_detection_yunet.onnx from the official OpenCV Model Zoo
    std::string model_path = "face_detection_yunet.onnx";
    cv::Ptr<cv::FaceDetectorYN> detector = cv::FaceDetectorYN::create(
        model_path, "", cv::Size(320, 320), 0.6f, 0.3f
    ); 

    // 3. Initialize CSRT Tracker (High accuracy, handles partial occlusion)
    cv::Ptr<cv::Tracker> tracker = cv::TrackerCSRT::create();

    cv::Mat frame;
    cv::Rect tracking_box;
    bool is_tracking = false;
    int frame_count = 0;

    while (cap.read(frame)) {
        if (frame.empty()) break;
        frame_count++;

        // Dynamically update detector input size to match the video frame
        detector->setInputSize(frame.size());

        // Re-detect every 30 frames to reset tracking drift
        if (!is_tracking || frame_count % 30 == 0) {
            cv::Mat faces;
            detector->detect(frame, faces);

            if (!faces.empty()) {
                // Get coordinates of the first detected face
                int x = static_cast<int>(faces.at<float>(0, 0));
                int y = static_cast<int>(faces.at<float>(0, 1));
                int w = static_cast<int>(faces.at<float>(0, 2));
                int h = static_cast<int>(faces.at<float>(0, 3));

                tracking_box = cv::Rect(x, y, w, h);

                // Re-initialize tracker with the newly detected box
                tracker = cv::TrackerCSRT::create();
                tracker->init(frame, tracking_box);
                is_tracking = true;
            }
            else {
                is_tracking = false; // No face in the scene
            }
        }
        else {
            // Update the tracker position for the current frame
            bool ok = tracker->update(frame, tracking_box);
            if (!ok) {
                is_tracking = false; // Tracker lost the face
            }
        }

        // Draw bounding box if tracking is active
        if (is_tracking) {
            cv::rectangle(frame, tracking_box, cv::Scalar(0, 255, 0), 2, 8);
            cv::putText(frame, "Tracking", cv::Point(tracking_box.x, tracking_box.y - 10),
                cv::FONT_HERSHEY_SIMPLEX, 0.6, cv::Scalar(0, 255, 0), 2);
        }
        else {
            cv::putText(frame, "Searching for face...", cv::Point(30, 30),
                cv::FONT_HERSHEY_SIMPLEX, 0.6, cv::Scalar(0, 0, 255), 2);
        }

        cv::imshow("Facial Tracker", frame);

        // Break loop on 'q' key press
        if (cv::waitKey(1) == 'q') {
            break;
        }
    }

    cap.release();
    cv::destroyAllWindows();
    return 0;
}