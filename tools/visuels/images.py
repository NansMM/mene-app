"""Découpe et compresse les visuels du site. Demande Pillow (AVIF inclus).
Usage : python3 tools/visuels/images.py DOSSIER_PHOTOS DOSSIER_CAPTURES"""
import pathlib,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
R,C=sys.argv[1:3]; D=str(pathlib.Path(__file__).resolve().parents[2]/'assets/img')+'/'
def red(im,w): return im if im.width==w else im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def capture(n): return Image.open(f'{C}/{n}.png').convert('RGB')
h=Image.open(f'{R}/hero.jpg').convert('RGB'); W,H=h.size
large=h.crop((0,H//4,W,3*H//4)); haut=red(h.crop((round(.34*W),0,W,H)),1100)
jobs=[(large,f'terrain-large-{W}.avif',44),(large,f'terrain-large-{W}.webp',58),(haut,'terrain-haut-1100.avif',38),(haut,'terrain-haut-1100.webp',50)]
for l in ('fr','en'):
    for n in ('visee','montrer'): jobs.append((red(capture(f'{n}-{l}'),760),f'{n}-{l}.webp',72))
    jobs.append((red(capture(f'fanny-{l}'),960),f'fanny-{l}.webp',76))
    for n in ('suivi','detail'):
        for t in ('clair','sombre'): jobs.append((red(capture(f'{n}-{l}-{t}'),760),f'{n}-{l}-{t}.webp',84))
def go(j):
    im,n,q=j; im.save(D+n,quality=q,**({'method':6} if n.endswith('webp') else {'speed':4})); return n,im.size
with ThreadPoolExecutor(6) as p:
    for r in p.map(go,jobs): print(*r)
