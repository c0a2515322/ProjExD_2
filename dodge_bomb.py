import math
import random
from pathlib import Path
import pygame as pg
WIDTH, HEIGHT = 1100, 650
FIG_DIR = Path(__file__).resolve().parent / "fig"
BIRD_STEP = 5
DODGE_DURATION_MS = 200
DODGE_COOLDOWN_MS = 3000
DODGE_MULTIPLIER = 3
HUD_FONTS = ("meiryo", "hiraginosans", "notosanscjkjp", "notosansjp", "ipagothic")
BOMB_BASE_SPEED = math.hypot(5, 5)
INERTIA_RADIUS = 300
DELTA = {
 pg.K_UP: (0, -BIRD_STEP),
 pg.K_DOWN: (0, BIRD_STEP),
 pg.K_LEFT: (-BIRD_STEP, 0),
 pg.K_RIGHT: (BIRD_STEP, 0),
}
def check_bound(rect: pg.Rect) -> tuple[bool, bool]:
 """横と縦の順に、矩形が画面内に収まっているかを返す。"""
 inside_x = 0 <= rect.left and rect.right <= WIDTH
 inside_y = 0 <= rect.top and rect.bottom <= HEIGHT
 return inside_x, inside_y
def move_bird(rect: pg.Rect, direction: tuple[int, int], dodging: bool) -> pg.Rect:
 """極限回避中は通常の3歩分進み、画面端では最後の有効な位置で止まる。"""
 for _ in range(DODGE_MULTIPLIER if dodging else 1):
  candidate = rect.move(direction)
  if not all(check_bound(candidate)):
   break
  rect = candidate
 return rect
def draw_dodge_status(screen: pg.Surface, font: pg.font.Font, elapsed_ms: int) -> None:
 """極限回避の操作、発動中の状態、再使用までの秒数を左上に表示する。"""
 if elapsed_ms < DODGE_DURATION_MS:
  status = "発動中"
  color = (255, 219, 132)
 elif elapsed_ms < DODGE_COOLDOWN_MS:
  tenths = math.ceil((DODGE_COOLDOWN_MS - elapsed_ms) / 100)
  status = f"あと{tenths / 10:.1f}秒"
  color = (202, 218, 234)
 else:
  status = "OK  [Space]"
  color = (161, 246, 210)
 label = font.render(f"極限回避  {status}", True, color)
 panel = pg.Rect(12, 12, max(240, label.get_width() + 24), label.get_height() + 8)
 pg.draw.rect(screen, (23, 36, 51), panel, border_radius=7)
 screen.blit(label, label.get_rect(midleft=(panel.left + 12, panel.centery)))
def spawn_bomb(image: pg.Surface, bird_rect: pg.Rect) -> pg.Rect:
 """こうかとんの開始位置から少し離れた、画面内の位置を選ぶ。"""
 safe_area = bird_rect.inflate(100, 100)
 rect = image.get_rect()
 while True:
  rect.x = random.randint(0, WIDTH - rect.width)
  rect.y = random.randint(0, HEIGHT - rect.height)
  if not rect.colliderect(safe_area):
   return rect
def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
 """停止時と8方向の移動量に対応するこうかとん画像を返す。"""
 left = pg.image.load(FIG_DIR / "3.png").convert_alpha()
 right = pg.transform.flip(left, True, False)
 step = BIRD_STEP
 poses = {
  (-step, -step): (left, -45),
  (0, -step): (right, 90),
  (step, -step): (right, 45),
  (-step, 0): (left, 0),
  (0, 0): (left, 0),
  (step, 0): (right, 0),
  (-step, step): (left, 45),
  (0, step): (right, -90),
  (step, step): (right, -45),
 }
 return {
  delta: pg.transform.rotozoom(image, angle, 0.9)
  for delta, (image, angle) in poses.items()
 }
def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
 """半径10から100の爆弾画像と、それぞれの速度倍率を用意する。"""
 images = []
 speed_factors = list(range(1, 11))
 for factor in speed_factors:
  radius = 10 * factor
  image = pg.Surface((2 * radius, 2 * radius))
  image.set_colorkey("black")
  pg.draw.circle(image, "red", (radius, radius), radius)
  images.append(image)
 return images, speed_factors
def calc_orientation(
 bomb: pg.Rect, bird: pg.Rect, velocity: tuple[float, float]
) -> tuple[float, float]:
 """遠くではこうかとんへ向かい、300ピクセル未満では今の速度を保つ。"""
 dx = bird.centerx - bomb.centerx
 dy = bird.centery - bomb.centery
 distance = math.hypot(dx, dy)
 if distance < INERTIA_RADIUS:
  return velocity
 return BOMB_BASE_SPEED * dx / distance, BOMB_BASE_SPEED * dy / distance
def advance_bomb(
 rect: pg.Rect, velocity: tuple[float, float], factor: int
) -> tuple[float, float]:
 """倍率に合わせて爆弾を移動し、壁で反射した後の基本速度を返す。"""
 vx, vy = velocity
 step_x, step_y = round(vx * factor), round(vy * factor)
 inside_x, inside_y = check_bound(rect.move(step_x, step_y))
 if not inside_x:
  vx, step_x = -vx, -step_x
 if not inside_y:
  vy, step_y = -vy, -step_y
 rect.move_ip(step_x, step_y)
 return vx, vy
def gameover(screen: pg.Surface) -> None:
 """画面を暗くし、泣くこうかとんと終了メッセージを5秒間表示する。"""
 overlay = pg.Surface(screen.get_size(), pg.SRCALPHA)
 overlay.fill((0, 0, 0, 200))
 screen.blit(overlay, (0, 0))
 text = pg.font.Font(None, 80).render("Game Over", True, "white")
 text_rect = text.get_rect(center=screen.get_rect().center)
 crying_bird = pg.image.load(FIG_DIR / "8.png").convert_alpha()
 screen.blit(text, text_rect)
 left = crying_bird.get_rect(midright=(text_rect.left - 20, text_rect.centery))
 right = crying_bird.get_rect(midleft=(text_rect.right + 20, text_rect.centery))
 screen.blit(crying_bird, left)
 screen.blit(crying_bird, right)
 pg.display.update()
 clock = pg.time.Clock()
 end_time = pg.time.get_ticks() + 5000
 while pg.time.get_ticks() < end_time:
  if any(event.type == pg.QUIT for event in pg.event.get()):
   return
  clock.tick(30)
def main() -> None:
 """矢印キーの入力を処理しながらゲーム画面を更新する。"""
 pg.display.set_caption("逃げろ！こうかとん")
 screen = pg.display.set_mode((WIDTH, HEIGHT))
 background = pg.image.load(FIG_DIR / "pg_bg.jpg").convert()
 screen_rect = screen.get_rect()
 bird_images = get_kk_imgs()
 bird_rect = bird_images[(0, 0)].get_rect(center=(300, 200))
 hud_font = pg.font.SysFont(HUD_FONTS, 20)
 dodge_started_at = -DODGE_COOLDOWN_MS
 dodge_direction = (0, 0)
 bomb_images, speed_factors = init_bb_imgs()
 bomb_rect = spawn_bomb(bomb_images[0], bird_rect)
 velocity = (5.0, 5.0)
 frame = 0
 clock = pg.time.Clock()
 while True:
  dodge_requested = False
  for event in pg.event.get():
   if event.type == pg.QUIT:
    return
   if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
    dodge_requested = True
  pressed = pg.key.get_pressed()
  dx, dy = 0, 0
  for key, (step_x, step_y) in DELTA.items():
   if pressed[key]:
    dx += step_x
    dy += step_y
  direction = (dx, dy)
  now = pg.time.get_ticks()
  elapsed = now - dodge_started_at
  if dodge_requested and direction != (0, 0) and elapsed >= DODGE_COOLDOWN_MS:
   dodge_direction = direction
   dodge_started_at = now
   elapsed = 0
  dodging = elapsed < DODGE_DURATION_MS
  if dodging:
   direction = dodge_direction
  bird_image = bird_images[direction]
  if bird_rect.size != bird_image.get_size():
   bird_rect = bird_image.get_rect(center=bird_rect.center)
   bird_rect.clamp_ip(screen_rect)
  bird_rect = move_bird(bird_rect, direction, dodging)
  level = min(frame // 500, len(bomb_images) - 1)
  bomb_image = bomb_images[level]
  if bomb_rect.size != bomb_image.get_size():
   bomb_rect = bomb_image.get_rect(center=bomb_rect.center)
   bomb_rect.clamp_ip(screen_rect)
  velocity = calc_orientation(bomb_rect, bird_rect, velocity)
  velocity = advance_bomb(bomb_rect, velocity, speed_factors[level])
  screen.blit(background, (0, 0))
  if bird_rect.colliderect(bomb_rect):
   gameover(screen)
   return
  screen.blit(bird_image, bird_rect)
  screen.blit(bomb_image, bomb_rect)
  draw_dodge_status(screen, hud_font, elapsed)
  pg.display.update()
  frame += 1
  clock.tick(50)
if __name__ == "__main__":
 pg.init()
 try:
  main()
 finally:
  pg.quit()
