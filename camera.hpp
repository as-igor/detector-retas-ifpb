#ifndef BARCODE_READER_CAMERA_HPP
#define BARCODE_READER_CAMERA_HPP

#include <map>
#include <opencv2/opencv.hpp>
#include <string>

class Camera {
  public:
    Camera(char id) : id_(id), capture_() { config_base_[7] = id; }

    bool Open();

    void Configure();

    bool Read(cv::OutputArray &frame) { return capture_.read(frame); }

  private:
    char id_;
    char config_base_[9] = "camera__";
    cv::VideoCapture capture_;
};

namespace cameras {

extern Camera cam_a;
extern Camera cam_b;
extern Camera cam_c;

void V4lConfig(std::string path, std::string property, int value);

Camera &Get(char letter);

} // namespace cameras

#endif
    
