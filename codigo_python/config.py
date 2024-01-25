class Config:
    def __init__(self):
        self.values = {
            "path": "/dev/video0",  # Example, replace with the actual path of your camera
            "width": 640,
            "height": 480,
            # Add other settings as needed
        }

    def get_property_name(self, key, camera_id):
        return self.values.get(f"camera_{camera_id}_{key}", self.values.get(key))
