"""styles.py 결과를 비교 그림 한 장으로: python style_sheet.py 입력폴더 출력파일"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; F = lambda s, b=0: ImageFont.truetype('/tmp/fonts/N%s.ttf' % ('ExtraBold' if b else 'Regular'), s)
T = [('A', '지금 그림체', '4등신, 매끈한 장난감 질감, 선 없음'), ('B', '귀여운 2등신', '큰 머리와 눈, 밝은 색, 굵은 갈색 선'), ('C', '만화 채색', '5등신, 두 단계 명암, 진한 검은 선'),
     ('D', '각진 로우폴리', '4등신, 면이 보이는 단순한 모양, 점 눈'), ('E', '어두운 판타지', '6등신, 칠과 긁힘 질감, 낮은 채도'), ('F', '네모 블록', '3등신, 블록을 쌓은 모양, 강한 색')]
W, H, G = 860, 900, 24; im = Image.new('RGB', (W*3+G*4, H*2+G*3), '#1d2129')
def fade(a, m=36):
    a = np.array(a.convert('RGBA')).astype(float); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; e = np.clip(np.minimum.reduce([x, w-1-x, y, h-1-y])/m, 0, 1); sh = a[..., 3] < 215
    a[..., 3] = np.where(sh, a[..., 3]*e, a[..., 3]); return Image.fromarray(a.astype(np.uint8))
for i, (s, t, d) in enumerate(T):
    c = Image.new('RGB', (W, H), '#7d8699'); dr = ImageDraw.Draw(c)
    for j, n in enumerate(('Falconer', 'Bulwark')):
        a = fade(Image.open(f'{D}/{s}_{n}_front.png')).resize((464, 630), Image.LANCZOS); c.paste(a, (-20+j*420, 62), a)
    dr.rectangle((0, H-222, W, H), fill='#66705f')
    for j, n in enumerate(('Falconer', 'Bulwark')):
        a = fade(Image.open(f'{D}/{s}_{n}_game.png'), 60).crop((0, 35, 300, 257)); c.paste(a, (230+j*260, H-222), a)
    dr.text((20, H-206), '게임 시점 크기', font=F(22), fill='#f2f4ee')
    dr.rectangle((0, 0, W, 84), fill='#2b313c'); dr.text((22, 18), s, font=F(42, 1), fill='#ffc94d'); dr.text((74, 12), t, font=F(30, 1), fill='white'); dr.text((74, 50), d, font=F(22), fill='#c9d0dc')
    im.paste(c, (G+(i % 3)*(W+G), G+(i//3)*(H+G)))
im.save(OUT)
