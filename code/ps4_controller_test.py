import pygame

# Initialize pygame
pygame.init()
pygame.joystick.init()

# Detect connected joysticks
if pygame.joystick.get_count() == 0:
    print("No joystick detected!")
else:
    joystick = pygame.joystick.Joystick(0)  # 0 for the first connected joystick
    joystick.init()

    print(f"Connected Joystick: {joystick.get_name()}")

    # Main loop to read inputs
    try:
        while True:
            pygame.event.pump()
            print(f"Axis {0}: {joystick.get_button(9)}")
            

    except KeyboardInterrupt:
        print("\nExiting...")
        pygame.quit()



