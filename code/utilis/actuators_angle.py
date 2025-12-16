from scipy.optimize import root
import numpy as np
def f(x):
    return 1.327e-10*x**5 - 7.894e-08*x**4 + 1.314e-05*x**3 - 0.001259*x**2 - 0.1502*x + 80.92



def get_angle(lengthIn):
    y = lengthIn

    def equation(x):
        return f(x)-y
    
    initial_guess = 0

    angle = root(equation,initial_guess)
    return np.clip(angle.x[0],0,280)
