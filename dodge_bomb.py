from pathlib import Path

import pygame as pg


WIDTH, HEIGHT = 1100, 650
FIG_DIR = Path(__file__).resolve().parent / "fig"
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}


def main() -> None:
    """矢印キーの入力を処理しながらゲーム画面を更新する。"""
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    background = pg.image.load(FIG_DIR / "pg_bg.jpg").convert()
    bird_image = pg.transform.rotozoom(pg.image.load(FIG_DIR / "3.png"), 0, 0.9)
    bird_rect = bird_image.get_rect(center=(300, 200))
    clock = pg.time.Clock()
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        pressed = pg.key.get_pressed()
        dx, dy = 0, 0
        for key, (step_x, step_y) in DELTA.items():
            if pressed[key]:
                dx += step_x
                dy += step_y
        bird_rect.move_ip(dx, dy)

        screen.blit(background, (0, 0))
        screen.blit(bird_image, bird_rect)
        pg.display.update()
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    try:
        main()
    finally:
        pg.quit()
