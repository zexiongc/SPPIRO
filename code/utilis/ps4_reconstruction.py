import pygame
import threading

joystick_values = None
def controller_init():
    # Initialize pygame
    pygame.init()
    pygame.joystick.init()
    joystick = pygame.joystick.Joystick(0)  # 0 for the first connected joystick
    joystick.init()

    #print(f"Connected Joystick: {joystick.get_name()}")
    return joystick

def get_joystick_values(joysitckIn):

    joystick = joysitckIn
    if pygame.joystick.get_count() == 0:
        print("No joystick detected!")
        return [0,0,0,0,0,0,0,0,0,0,0,0,0]
    else:
        pygame.event.pump()
        # joy_x = joystick.get_axis(0)
        # joy_y = joystick.get_axis(1)
        joy_z = joystick.get_axis(3)
        anchor1_expand = joystick.get_axis(5)
        anchor1_close = joystick.get_button(10)
        anchor2_expand = joystick.get_axis(4)
        anchor2_close = joystick.get_button(9)
        high_v = joystick.get_button(2)
        low_v = joystick.get_button(3)
        cross_up = joystick.get_button(11)
        cross_down = joystick.get_button(12)
        cross_left = joystick.get_button(13)
        cross_right = joystick.get_button(14)
        O_butt = joystick.get_button(1)
        X_but = joystick.get_button(0)
        

       
        # return [joy_x,joy_y,joy_z,anchor1_expand,anchor1_close, anchor2_expand,anchor2_close,high_v,low_v]
        return [anchor1_expand,anchor1_close, anchor2_expand,anchor2_close,high_v,low_v, cross_up,cross_down,cross_left,cross_right,O_butt,X_but,joy_z]

def controller_thread():
    global joystick_values
    joy = controller_init()

    while True:
        joystick_values = get_joystick_values(joy)



    
# p1 = controller_init()
# while 1:
#     get_joystick_values(p1)
