camera_params = {
	"brightness": 0, # min=-64 max=64 step=1 default=0 value=0
	"contrast": 50, # min=0 max=100 step=1 default=50 value=50
	"saturation": 50, # min=0 max=100 step=1 default=50 value=50
	"hue": 0, # min=-180 max=180 step=1 default=0 value=0
	"white_balance_automatic": 1, # default=1 value=1
	"gamma": 300, # min=100 max=500 step=1 default=300 value=300
	"power_line_frequency": 1, # min=0 max=2 default=1 value=1 (50 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz
	"white_balance_temperature": 4600, # min=2800 max=6500 step=10 default=4600 value=4600 flags=inactive
	"sharpness": 2, # min=0 max=15 step=1 default=2 value=2
	"backlight_compensation": 0, # min=0 max=2 step=1 default=0 value=0
	"auto_exposure": 3, # min=0 max=3 default=3 value=3 (Aperture Priority Mode) 1: Manual Mode 3: Aperture Priority Mode
	"exposure_time_absolute": 166, # min=50 max=10000 step=1 default=166 value=166 flags=inactive
}

comentario_params = {
	"brightness": "min=-64 max=64 step=1 default=0 value=0",
	"contrast": "min=0 max=100 step=1 default=50 value=50",
	"saturation": "min=0 max=100 step=1 default=50 value=50",
	"hue": "min=-180 max=180 step=1 default=0 value=0",
	"white_balance_automatic": "default=1 value=1",
	"gamma": "min=100 max=500 step=1 default=300 value=300",
	"power_line_frequency": "min=0 max=2 default=1 value=1 (50 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz",
	"white_balance_temperature": "min=2800 max=6500 step=10 default=4600 value=4600 flags=inactive",
	"sharpness": "min=0 max=15 step=1 default=2 value=2",
	"backlight_compensation": "min=0 max=2 step=1 default=0 value=0",
	"auto_exposure": "min=0 max=3 default=3 value=3 (Aperture Priority Mode) 1: Manual Mode 3: Aperture Priority Mode",
	"exposure_time_absolute": "min=50 max=10000 step=1 default=166 value=166 flags=inactive",
	"path": "/dev/video0",
}
