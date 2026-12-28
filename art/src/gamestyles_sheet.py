"""3단계: 이름표를 붙여 네 개씩 한 장으로. python gamestyles_sheet.py 폴더 출력폴더 글꼴폴더"""
import sys
from PIL import Image, ImageDraw, ImageFont
D, O, FT = sys.argv[1:4]; F = lambda s, b=0: ImageFont.truetype(f'{FT}/N{"ExtraBold" if b else "Regular"}.ttf', s)
T = [('hero', '워크래프트 3풍', '큰 손과 어깨, 굵은 팔다리, 붓으로 칠한 질감'), ('anime', '원신, 젤다풍 애니메이션', '긴 다리, 밝고 깨끗한 색, 가는 선'), ('comic', '하데스풍 잉크 만화', '굵은 검은 선, 새까만 그림자, 강한 색 대비'), ('hollow', '할로우 나이트풍 가면 동화', '가면과 망토, 어두운 배경에 푸른 빛'),
     ('pen', '돈 스타브풍 펜 그림', '삐뚤빼뚤한 선, 빗금 그림자, 빛바랜 색'), ('bean', '폴가이즈풍 콩 인형', '둥근 몸통 하나, 반질한 장난감, 사탕 색'), ('pixel', '옥토패스 트래블러풍 픽셀', '도트 캐릭터, 빛과 흐림을 넣은 배경'), ('ink', '오카미풍 수묵화', '먹 번짐과 붓선, 붉은색만 강조')]
for p in range(2):
    im = Image.new('RGB', (1200*2+72, (1218+96)*2+72), '#14171d'); d = ImageDraw.Draw(im)
    for i, (s, t, u) in enumerate(T[p*4:p*4+4]):
        x, y = 24+(i % 2)*1224, 24+(i//2)*(1218+96+24); d.rectangle((x, y, x+1199, y+95), fill='#2b313c'); d.text((x+24, y+18), str(p*4+i+1), font=F(54, 1), fill='#ffc94d'); d.text((x+84, y+12), t, font=F(36, 1), fill='white'); d.text((x+84, y+56), u, font=F(26), fill='#c9d0dc'); im.paste(Image.open(f'{D}/card_{s}.png'), (x, y+96))
    im.save(f'{O}/game-styles-{p*4+1}-{p*4+4}.png')
