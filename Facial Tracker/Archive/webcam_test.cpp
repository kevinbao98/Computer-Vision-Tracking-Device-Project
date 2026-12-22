#include <opencv2/opencv.hpp>
#include <iostream>

int main() {
	cv::VideoCapture cap(0);
	cv::Mat frame;

	while (true) {
		cap >> frame;
		cv::imshow("Live Web Cam", frame);

		if (cv::waitKey(30) == 27) {
			break;
		}
	}

	cap.release();
	cv::destroyAllWindows;
	return 0;
}