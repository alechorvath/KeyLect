from pathlib import Path

import pygame.font

pygame.font.init()

def render(surface, color, text, font, size, x_y, centered=False, alpha=255):
    font_path = Path('assets/fonts') / font
    if font in ('tales_of_scare_fx.ttf', 'tales_of_scare_fx_filled.ttf') and not font_path.is_file():
        font_path = font_path.with_name('font.ttf')
    load_font = pygame.font.Font(str(font_path), size)
    rend_text = load_font.render(text, True, pygame.Color(color))
    rend_text.set_alpha(alpha)
    if centered:
        text_rect = rend_text.get_rect()
        x = x_y[0] - text_rect.width / 2
        y = x_y[1] - text_rect.height / 2
    else:
        x, y = x_y
    surface.blit(rend_text, (x, y))
