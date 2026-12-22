import pygame
import cv2
import numpy as np

VIDEO= "eye.mp4"
COLS=110
FONT_SIZE=11
BG=(5,5,20)
INK=(240,220,205)
INTRO=5.0
RAMP=" .:-=+*#%@"
HIDE_BLACKOUTS=True

def find_box(path):
  cap = cv2.VideoCapture(path)
  y0= x0 = 10**9
  y1= x1 =0
  n=0
  while True:
    ok, f= cap.read()
    if not ok:
      break
    if n%20==0:
      g= cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
      ys, xs = np.where(g>12)
      if len(ys):
        y0, y1= min(y0, ys.min()),max(y1, ys.max())
        x0, x1= min(x0, xs.min()),max(x1, xs.max())
    n+=1
  return y0, y1+1, x0,x1+1

def load_frames(path):
  y0,y1,x0,x1= find_box(path)
  rows= int(COLS * (y1- y0)/(x1-x0)*0.5)
  cap=cv2.VideoCapture(path)
  fps= cap.get(cv2.CAP_PROP_FPS) or 30
  raw, bright = [], []
  while True:
    ok, f= cap.read()
    if not ok:
      break
    g= cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    bright.append(g.mean())
    small = cv2.resize(g,(COLS,rows), interpolation = cv2.INTER_AREA)
    raw.append(small.astype(np.float32))



  dark=np.array(bright)< np.median(bright) * 0.4
  good= np.stack([r for r, d in zip(raw, dark) if not d])
  lo, hi = np.percentile(good,2), np.percentile(good, 98)

  frames, last = [], None
  for g, is_dark in zip(raw, dark):
    if HIDE_BLACKOUTS and is_dark and last is not None:
      frames.append(last)
      continue
    g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)
    last= (g* (len(RAMP)-1)).astype(int).tolist()
    frames.append(last)
  return frames, fps, rows


def main():
  pygame.init()
  frames, fps, rows = load_frames(VIDEO)
  font = pygame.font.SysFont("consolas,menlo,dejavusansmono",11)
  cw, ch = font.size("M")[0], font.get_linesize()
  screen = pygame.display.set_mode((COLS * cw, rows* ch))
  pygame.display.set_caption("ASCII Eyes")
  glyphs = [font.render(c,True, INK) for c in RAMP]
  
  
  appear = np.random.default_rng(7).random((rows,COLS)).tolist()
  clock = pygame.time.Clock()
  start = pygame.time.get_ticks()

  running = True
  while running:
    for e in pygame.event.get():
      if e.type == pygame.QUIT:
        running =  False
      if e.type == pygame.KEYDOWN and e.key== pygame.K_ESCAPE:
        running= False

    t= (pygame.time.get_ticks()-start)/1000
    reveal =  min(1.0, t/ INTRO)
    grid= frames[int(t * fps) % len(frames)]


    screen.fill(BG)
    for r in range(rows):
      for c in range(COLS):
        k= grid[r][c]
        if k and appear [r][c] <= reveal:
          screen.blit(glyphs[k],(c * cw, r * ch))

    pygame.display.flip()
    clock.tick(fps)

  pygame.quit()


if __name__ == "__main__":
  main()


