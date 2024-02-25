class Config:
    def __init__(self, params_array):
        # Set attributes dynamically based on the provided params dictionary
        for params in params_array:
            for key, value in params.items():
                setattr(self, key, value)
