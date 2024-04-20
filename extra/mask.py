import numpy as np
from extra.extra import show_img

def generate_mask(m : float, c : int, img_width : int, img_height : int):
    x_values = np.arange(0, img_width, 1)
    y_values = (m * x_values + c).astype('int')
    m = np.zeros((img_height, img_width), dtype=np.uint8) # Initialize m with zero
    m = np.where(np.arange(img_height)[:, None] < y_values, 255, 0).astype('uint8')
    return m

if __name__ == "__main__":
    m = 0.017521902377972465
    c = 359
    k = generate_mask(m, c, 800, 600)
    show_img(k)