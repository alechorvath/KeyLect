import pygame

def get_frame(sheet, size, f):
    frame = pygame.Surface(size).convert_alpha()
    frame.blit(sheet, (size[0] * -f, 0))
    return frame

class Anim:
    def __init__(self, sheet, frame_size, frame_count):
        self.frames = []
        for f in range(frame_count):
            self.frames.append(get_frame(sheet, frame_size, f))
