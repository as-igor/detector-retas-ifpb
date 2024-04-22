import numpy as np
from typing import Tuple
from extra.extra import show_img


def generate_mask(coeficiente_angular : float, coeficiente_linear : int, img_shape : Tuple[int, int]):
    img_height, img_width = img_shape
    x_values = np.arange(0, img_width, 1)
    y_values = (coeficiente_angular * x_values + coeficiente_linear).astype('int')
    mask = np.zeros((img_height, img_width), dtype=np.uint8)
    mask = np.where(np.arange(img_height)[:, None] < y_values, 255, 0).astype('uint8')
    return mask

if __name__ == "__main__":
    m = 0.017521902377972465
    c = 359
    k = generate_mask(m, c, (600, 800))
    show_img(k)