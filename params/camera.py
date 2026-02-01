camera_params = {
	"brightness": 32, # min=-64 max=64 step=1 default=0 value=32
	"contrast": 36, # min=0 max=95 step=1 default=36 value=36
	"saturation": 54, # min=0 max=100 step=1 default=54 value=54
	"hue": 0, # min=-2000 max=2000 step=100 default=0 value=0
	"white_balance_automatic": 1, # default=1 value=1
	"gamma": 120, # min=100 max=300 step=1 default=120 value=120
	"power_line_frequency": 2, # min=0 max=2 default=1 value=2 (60 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz
	"white_balance_temperature": 6500, # min=2800 max=6500 step=1 default=4600 value=6500 flags=inactive
	"sharpness": 7, # min=0 max=7 step=1 default=0 value=7
	"backlight_compensation": 0, # min=0 max=3 step=1 default=2 value=0
	"auto_exposure": 1, # min=0 max=3 default=3 value=1 (Manual Mode) 1: Manual Mode 3: Aperture Priority Mode
	"exposure_time_absolute": 312, # min=78 max=10000 step=1 default=312 value=312
	"focus_absolute": 0, # min=0 max=15 step=1 default=0 value=0 flags=inactive
	"focus_automatic_continuous": 1, # default=1 value=1
}

comentario_params = {
	"brightness": "min=-64 max=64 step=1 default=0 value=32",
	"contrast": "min=0 max=95 step=1 default=36 value=36",
	"saturation": "min=0 max=100 step=1 default=54 value=54",
	"hue": "min=-2000 max=2000 step=100 default=0 value=0",
	"white_balance_automatic": "default=1 value=1",
	"gamma": "min=100 max=300 step=1 default=120 value=120",
	"power_line_frequency": "min=0 max=2 default=1 value=2 (60 Hz) 0: Disabled 1: 50 Hz 2: 60 Hz",
	"white_balance_temperature": "min=2800 max=6500 step=1 default=4600 value=6500 flags=inactive",
	"sharpness": "min=0 max=7 step=1 default=0 value=7",
	"backlight_compensation": "min=0 max=3 step=1 default=2 value=0",
	"auto_exposure": "min=0 max=3 default=3 value=1 (Manual Mode) 1: Manual Mode 3: Aperture Priority Mode",
	"exposure_time_absolute": "min=78 max=10000 step=1 default=312 value=312",
	"focus_absolute": "min=0 max=15 step=1 default=0 value=0 flags=inactive",
	"focus_automatic_continuous": "default=1 value=1",
	"path": "/dev/video2",
}
