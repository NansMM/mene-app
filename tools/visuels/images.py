"""Découpe et compresse les visuels du site. Demande Pillow (AVIF inclus).
Usage : python3 tools/visuels/images.py DOSSIER_RENDUS DOSSIER_CAPTURES"""
import pathlib,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
R,C=sys.argv[1:3]; D=str(pathlib.Path(__file__).resolve().parents[2]/'assets/img')+'/'
jobs=[]
h=Image.open(f'{R}/hero.png').convert('RGB'); W,H=h.size
large=h.crop((0,H//4,W,3*H//4)); haut=h.crop((round(.34*W),0,W,H))
def red(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
jobs+=[(red(large,1600),'terrain-large-1600.avif',46),(red(large,1600),'terrain-large-1600.webp',62),(large,'terrain-large-2560.avif',46)]
jobs+=[(red(haut,1100),'terrain-haut-1100.avif',44),(red(haut,1100),'terrain-haut-1100.webp',58)]
for l in ('fr','en'):
    for n in ('visee','montrer'): jobs.append((red(Image.open(f'{C}/{n}-{l}.png').convert('RGB'),760),f'{n}-{l}.webp',72))
    a=red(Image.open(f'{C}/fanny-{l}.png').convert('RGB'),960); jobs.append((a,f'fanny-{l}.webp',76))
    for n in ('suivi','detail'):
        for t in ('clair','sombre'): jobs.append((red(Image.open(f'{C}/{n}-{l}-{t}.png').convert('RGB'),760),f'{n}-{l}-{t}.webp',84))
def go(j):
    im,n,q=j; im.save(D+n,quality=q,**({'method':6} if n.endswith('webp') else {'speed':4})); return n,im.size
with ThreadPoolExecutor(6) as p:
    for r in p.map(go,jobs): print(*r)
