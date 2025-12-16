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
        return [0,0,0,0,0,0,0,0,0,0,0,0,0,0]
    else:
        pygame.event.pump()

        cross_up = joystick.get_button(11)
        cross_left = joystick.get_button(13)
        cross_right = joystick.get_button(14)

        
        print(cross_up)
        return [ cross_up,cross_left,cross_right]

def controller_thread():
    global joystick_values
    joy = controller_init()

    while True:
        joystick_values = get_joystick_values(joy)



    
p1 = controller_init()
while 1:
    get_joystick_values(p1)
