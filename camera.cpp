#include <string>

#include <config.hpp>

#include "camera.hpp"

using std::string;

namespace cameras {

Camera cam_a('a');
Camera cam_b('b');
Camera cam_c('c');

Camera &Get(char letter) {
    switch (letter) {
    case 'b':
        return cameras::cam_b;
    case 'c':
        return cameras::cam_c;
    default:
        return cameras::cam_a;
    }
}

} // namespace cameras

void V4lConfig(string path, string property, int value) {
    string command = "v4l2-ctl -d ";
    command += path;
    command += " -c ";
    command += property;
    command += "=";
    command += std::to_string(value);
    system(command.c_str());
}

bool Camera::Open() {
    string path = config::values[config_base_]["path"].as<string>();
    capture_.open(path, cv::CAP_V4L2);

    if (!capture_.isOpened()) {
        std::cerr << "ERROR! Unable to open camera\n";
        std::cerr << path << std::endl;
        return false;
    }

    // video codec setting needed to get 1080p 30fps
    capture_.set(
        cv::CAP_PROP_FOURCC, cv::VideoWriter::fourcc('M', 'J', 'P', 'G'));

    int width = config::values["width"].as<int>();
    int height = config::values["height"].as<int>();
    capture_.set(cv::CAP_PROP_FRAME_WIDTH, width);
    capture_.set(cv::CAP_PROP_FRAME_HEIGHT, height);

    return true;
}

void Camera::Configure() {
    using cameras::V4lConfig;

    std::vector<string> params = {
        "brightness",
        "contrast",
        "exposure_absolute",
        "focus_absolute",
        "white_balance_temperature",
        "gain"};
    string path = config::values[config_base_]["path"].as<string>();

    // common settings
    V4lConfig(path, "exposure_auto_priority", 0);
    V4lConfig(path, "exposure_auto", 1); // manual mode
    V4lConfig(path, "focus_auto", 0);
    V4lConfig(path, "white_balance_temperature_auto", 0);
    for (string p : params) {
        V4lConfig(path, p, config::values[config_base_][p].as<int>());
    }
}
