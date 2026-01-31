camera_params = {
	"brightness": 100, # min=0 max=255 step=1 default=128 value=100
	"contrast": 255, # min=0 max=255 step=1 default=128 value=255
	"saturation": 255, # min=0 max=255 step=1 default=128 value=255
	"white_balance_automatic": 1, # default=1 value=1
	"gain": 191, # min=0 max=255 step=1 default=0 value=191
	"power_line_frequency": 1, # min=0 max=2 default=2 value=1 (50 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz
	"white_balance_temperature": 2894, # min=2000 max=6500 step=1 default=4000 value=2894 flags=inactive
	"sharpness": 150, # min=0 max=255 step=1 default=128 value=150
	"backlight_compensation": 0, # min=0 max=1 step=1 default=0 value=0
	"auto_exposure": 3, # min=0 max=3 default=3 value=3 (Aperture Priority Mode) 1: Manual Mode 3: Aperture Priority Mode
	"exposure_time_absolute": 300, # min=3 max=2047 step=1 default=250 value=300 flags=inactive
	"exposure_dynamic_framerate": 1, # default=0 value=1
	"pan_absolute": 0, # min=-36000 max=36000 step=3600 default=0 value=0
	"tilt_absolute": 0, # min=-36000 max=36000 step=3600 default=0 value=0
	"focus_absolute": 0, # min=0 max=250 step=5 default=0 value=0 flags=inactive
	"focus_automatic_continuous": 1, # default=1 value=1
	"zoom_absolute": 100, # min=100 max=500 step=1 default=100 value=100
}

comentario_params = {
	"brightness": "min=0 max=255 step=1 default=128 value=100",
	"contrast": "min=0 max=255 step=1 default=128 value=255",
	"saturation": "min=0 max=255 step=1 default=128 value=255",
	"white_balance_automatic": "default=1 value=1",
	"gain": "min=0 max=255 step=1 default=0 value=191",
	"power_line_frequency": "min=0 max=2 default=2 value=1 (50 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz",
	"white_balance_temperature": "min=2000 max=6500 step=1 default=4000 value=2894 flags=inactive",
	"sharpness": "min=0 max=255 step=1 default=128 value=150",
	"backlight_compensation": "min=0 max=1 step=1 default=0 value=0",
	"auto_exposure": "min=0 max=3 default=3 value=3 (Aperture Priority Mode) 1: Manual Mode 3: Aperture Priority Mode",
	"exposure_time_absolute": "min=3 max=2047 step=1 default=250 value=300 flags=inactive",
	"exposure_dynamic_framerate": "default=0 value=1",
	"pan_absolute": "min=-36000 max=36000 step=3600 default=0 value=0",
	"tilt_absolute": "min=-36000 max=36000 step=3600 default=0 value=0",
	"focus_absolute": "min=0 max=250 step=5 default=0 value=0 flags=inactive",
	"focus_automatic_continuous": "default=1 value=1",
	"zoom_absolute": "min=100 max=500 step=1 default=100 value=100",
	"path": "/dev/video0",
}
