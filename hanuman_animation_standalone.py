"""
JAI HANUMAN - photo se text-animation (Python + pygame + OpenCV)

Install :  pip install pygame
Run     :  python hanuman_animation_standalone.py
           (koi photo ya file nahi chahiye - Hanuman ji ki photo is file ke andar hi hai)

Kya hota hai:
  1. Hanuman ji ki cut-out photo file ke andar se hi load hoti hai (bahar se kuch nahi)
  2. Photo ke pixels "JAI SHRI RAM" ke akshar ban jate hain
  3. Akshar upar se smoothly girte hue sir se paon tak step by step jud jate hain
  4. Aakhir me akshar pighal kar asli photo me badal jate hain, peeche halo + "JAI HANUMAN"

Keys :  SPACE = pause   R = dobara shuru   ESC = band
"""
import sys, os, math, random
import base64, io
import pygame

# ================= SETTINGS (yahan se badlo) =================
WIN_W, WIN_H = int(os.environ.get("HANU_W", 900)), int(os.environ.get("HANU_H", 1000))
SPEED   = 1.0                    # 0.5 = aur dheema, 2.0 = tez
PHRASE  = "JAI SHRI RAM  "       # photo isi text se banegi
TITLE   = "JAI HANUMAN"
CELL_W, CELL_H = 6, 9            # akshar ka size (bada karoge to kam akshar lagenge)
FIG_H   = 0.80                   # window ki kitni height me Hanuman ji aayen
BAND_START = [3.0, 5.4, 7.8, 10.2, 12.6, 15.0]   # sir, seena, bhujayein, kamar, pair, paon kab shuru hon
BAND_DUR, FLY = 2.2, 1.5         # ek hisse ke akshar kitni der me aayein / ek akshar kitni der udega
HALO_START, T_PHOTO, T_FINALE = 0.0, 18.0, 22.0
# ==============================================================

pygame.init()
screen = pygame.display.set_mode((WIN_W, WIN_H))
pygame.display.set_caption("Jai Hanuman")
clamp = lambda v: max(0.0, min(1.0, v))
ease = lambda x: 1 - (1 - clamp(x)) ** 3
ease2 = lambda x: clamp(x) * clamp(x) * (3 - 2 * clamp(x))

# ---------- 1. photo file ke andar hi hai (sabse neeche DATA me) ----------
def load_embedded():
    raw = open(__file__, encoding="utf-8").read().split("#DATA" + "-START")[1].split("\n")
    jpg = base64.b64decode("".join(l[3:] for l in raw if l.startswith("#P ")))
    msk = base64.b64decode("".join(l[3:] for l in raw if l.startswith("#M ")))
    pic = pygame.image.load(io.BytesIO(jpg), "p.jpg").convert_alpha()      # rang
    pic.blit(pygame.image.load(io.BytesIO(msk), "m.png").convert_alpha(), (0, 0),
             special_flags=pygame.BLEND_RGBA_MULT)                         # kinara (aasmaan hata hua)
    return pic

src = load_embedded()
bw, bh = src.get_size()
sc = min(WIN_W * 0.92 / bw, WIN_H * FIG_H / bh)
fw, fh = int(bw * sc), int(bh * sc)
FX, FY = (WIN_W - fw) // 2, int(WIN_H * 0.10)
photo = pygame.transform.smoothscale(src, (fw, fh))
sil = photo.copy(); sil.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT); sil.fill((255, 150, 50, 0), special_flags=pygame.BLEND_RGBA_ADD)
rim = pygame.Surface((fw, fh)); rim.blit(sil, (0, 0))                      # kinare ki sunehri chamak
rim = pygame.transform.smoothscale(pygame.transform.smoothscale(rim, (fw // 8, fh // 8)), (fw, fh))

# ---------- 2. pixel -> akshar ----------
font = pygame.font.SysFont("consolas,couriernew,dejavusansmono,menlo,monospace", CELL_H + 1, bold=True)
ADV = font.size("M")[0]
gw, gh = -(-fw // CELL_W), -(-fh // CELL_H)
small = pygame.transform.smoothscale(photo, (gw, gh))                      # har akshar ke liye ek pixel
EDGES = [0, .15, .38, .58, .72, .90, 1.01]                      # 6 hisse: sir ... paon
chars = []                                                       # [tx, ty, akshar, rang, band, rank, sx, sy]
for gy in range(gh):
    for gx in range(gw):
        r, g, b_, a = small.get_at((gx, gy))
        if a > 110:
            k_ = 255 / max(a, 1)                                 # kinare par rang theek karna
            col = tuple(int(min(255, v * k_ * 1.35 + 20)) for v in (r, g, b_))
            band = next(i for i in range(6) if EDGES[i] <= gy / gh < EDGES[i + 1])
            tx, ty = FX + gx * CELL_W + CELL_W / 2, FY + gy * CELL_H + CELL_H / 2
            chars.append([tx, ty, PHRASE[(gy * 3 + gx) % len(PHRASE)], col, band,
                          0.0, tx + random.uniform(-260, 260), ty - random.uniform(220, 520)])
for b in range(6):
    mine = sorted((c for c in chars if c[4] == b), key=lambda c: c[1] + random.uniform(0, 26))
    for r, c in enumerate(mine):
        c[5] = r / max(1, len(mine) - 1)                       # ek hisse ke andar kaun pehle aaye

glyphs = {}
def glyph(ch, col):
    k = (ch, col[0] >> 4, col[1] >> 4, col[2] >> 4)
    if k not in glyphs:
        glyphs[k] = font.render(ch, True, (k[1] << 4 | 8, k[2] << 4 | 8, k[3] << 4 | 8))
    return glyphs[k]

# ---------- background, halo, rain ----------
bg = pygame.Surface((WIN_W, WIN_H))
for y in range(WIN_H):
    k = y / WIN_H
    pygame.draw.line(bg, (int(30 - 22 * k), int(8 - 5 * k), int(8 - 3 * k)), (0, y), (WIN_W, y))
xs_ = [x for y in range(0, fh // 10, 3) for x in range(0, fw, 3) if photo.get_at((x, y))[3] > 128]
HC = (FX + (sum(xs_) / len(xs_) if xs_ else fw / 2), FY + 0.085 * fh)     # sir ka center (halo yahin banta hai)
HR = int(0.15 * fh)
halo = pygame.Surface((HR * 2, HR * 2), pygame.SRCALPHA)
for i in range(HR, 0, -3):
    pygame.draw.circle(halo, (200, 90, 20, int(46 * (1 - i / HR) ** 1.5 + 6)), (HR, HR), i)
pygame.draw.circle(halo, (255, 190, 70, 200), (HR, HR), HR - 2, max(2, HR // 45))
rays = pygame.Surface((HR * 2 + 140, HR * 2 + 140), pygame.SRCALPHA)
RC = rays.get_width() // 2
for i in range(24):
    a = i * math.tau / 24; L = HR + 24 + 12 * (i % 2)
    pygame.draw.polygon(rays, (255, 190, 60, 190), [(RC + (HR + 5) * math.cos(a - .04), RC + (HR + 5) * math.sin(a - .04)),
                        (RC + L * math.cos(a), RC + L * math.sin(a)), (RC + (HR + 5) * math.cos(a + .04), RC + (HR + 5) * math.sin(a + .04))])
rain = [[random.uniform(0, WIN_W), random.uniform(-WIN_H, 0), random.uniform(80, 220), random.randint(8, 18), random.random()] for _ in range(130)]
embers = [[random.random() * WIN_W, random.random() * WIN_H, 20 + random.random() * 50, random.random() * 6.3] for _ in range(50)]
words = [[random.random() * WIN_W, WIN_H + random.random() * 400, 25 + random.random() * 35] for _ in range(7)]
small_f = pygame.font.SysFont("consolas,couriernew,dejavusansmono,menlo,monospace", 16, bold=True)
big = pygame.font.SysFont("georgia,timesnewroman,dejavuserif", int(60 * min(1, WIN_W / 900)), bold=True)
layer = pygame.Surface((WIN_W, WIN_H))
state = {"last": 0.0}

def render(t, now):
    dt = max(0.0, min(0.1, now - state["last"])) if state["last"] else 0.033
    state["last"] = now
    screen.blit(bg, (0, 0))
    hp = ease2((t - HALO_START) / 3.0)
    if hp > 0:                                                  # halo + kirnein
        sz = int(HR * 2 * (0.4 + 0.6 * hp))
        h2 = pygame.transform.smoothscale(halo, (sz, sz)); h2.set_alpha(int(255 * hp))
        screen.blit(h2, h2.get_rect(center=HC))
        rr = pygame.transform.rotozoom(rays, now * 6, 0.6 + 0.4 * hp); rr.set_alpha(int(190 * hp))
        screen.blit(rr, rr.get_rect(center=HC))
    layer.fill((0, 0, 0))
    if hp > 0:                                                  # girte hue akshar (rain)
        for s in rain:
            s[1] += s[2] * dt
            if s[1] - s[3] * CELL_H > WIN_H: s[0], s[1] = random.uniform(0, WIN_W), random.uniform(-200, 0)
            for j in range(s[3]):
                y = s[1] - j * CELL_H
                if 0 <= y < WIN_H:
                    b = (1 - j / s[3]) * 0.7 * hp
                    layer.blit(glyph(PHRASE[(j + int(s[4] * 7)) % len(PHRASE)], (int(255 * b), int(150 * b), int(50 * b))), (s[0], y))
    pk = ease2((t - T_PHOTO) / 2.8)                             # photo me badalna
    tb = 1 - 0.8 * pk
    for tx, ty, ch, col, band, rank, sx, sy in chars:           # akshar udte hue apni jagah par
        age = t - (BAND_START[band] + BAND_DUR * rank)
        if age <= 0: continue
        k = ease(age / FLY)
        b = min(1.0, k * 1.6) * tb
        f = clamp(1 - (age - FLY) / 0.5) * 0.7 if age > FLY else 0.0
        c = (int(min(255, col[0] * b + (255 - col[0] * b) * f)), int(min(255, col[1] * b + (255 - col[1] * b) * f)),
             int(min(255, col[2] * b + (255 - col[2] * b) * f)))
        layer.blit(glyph(ch, c), (sx + (tx - sx) * k - ADV / 2, sy + (ty - sy) * k - CELL_H / 2))
    if t > 5 and hp > 0:
        for e in embers:
            e[1] -= e[2] * dt; e[0] += math.sin(now + e[3]) * 0.4
            if e[1] < -5: e[0], e[1] = random.random() * WIN_W, WIN_H + 5
            pygame.draw.circle(layer, (255, 150, 40), (int(e[0]), int(e[1])), 2)
    if t > T_FINALE:                                            # naam + tairte shabd
        k = ease2((t - T_FINALE) / 1.8)
        txt = big.render(TITLE, True, (int(255 * k), int(205 * k), int(80 * k)))
        layer.blit(txt, txt.get_rect(center=(WIN_W // 2, int(WIN_H * 0.945))))
        for w in words:
            w[1] -= w[2] * dt
            if w[1] < -30: w[0], w[1] = random.random() * WIN_W, WIN_H + 20
            v = int(255 * clamp(w[1] / WIN_H) * 0.6 * k)
            layer.blit(small_f.render("JAI SHRI RAM", True, (v, int(v * .7), int(v * .2))), (w[0], w[1]))
    gl = pygame.transform.smoothscale(pygame.transform.smoothscale(layer, (WIN_W // 5, WIN_H // 5)), (WIN_W, WIN_H))
    screen.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    for _ in range(2): screen.blit(gl, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    if pk > 0:                                                  # asli photo dheere ubharti hai
        v = int(255 * 0.8 * pk * (0.75 + 0.25 * math.sin(now * 2.2)))
        r2 = rim.copy(); r2.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        screen.blit(r2, (FX, FY), special_flags=pygame.BLEND_RGB_ADD)
        photo.set_alpha(int(255 * pk)); screen.blit(photo, (FX, FY))

def main():
    clock, t0, paused_at = pygame.time.Clock(), pygame.time.get_ticks(), None
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t0, paused_at = pygame.time.get_ticks(), None
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                if paused_at is None: paused_at = pygame.time.get_ticks()
                else: t0 += pygame.time.get_ticks() - paused_at; paused_at = None
        real = ((paused_at or pygame.time.get_ticks()) - t0) / 1000
        render(real * SPEED, real)
        pygame.display.flip(); clock.tick(60)

if __name__ == "__main__":
    main()


#DATA-START (photo ka data - isko mat chhedna)
#P /9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAQDAwQDAwQEBAQFBQQFBwsHBwYGBw4KCggLEA4RERAOEA8SFBoWEhMYEw8QFh8XGBsbHR0dERYgIh
#P 8cIhocHRz/2wBDAQUFBQcGBw0HBw0cEhASHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBwcHBz/wAARCAMZ
#P AaQDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhBy
#P JxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKT
#P lJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAA
#P AAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRom
#P JygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExc
#P bHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwD8/wCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKK
#P KACivo/4X+CbfwUYb3VXsjq07ZHnBWWAgEeWr4zkhiGIODwBkDJ1fG/wG0HV5U1Owuf7BWeNXKJEHhwBgjZlcMeOQccdMkmvLlm1CFf2E9PPoe
#P h/ZtZ0fbLY+W6K9W8R/AvVdMsUu9GuW1gDcZIlgEMiqBkMqljv6EYHOcYBzxxQ8BeK2OB4Y1on2sJf/ia9GFSE1eLucLhJOzRz1FFFWSFFFFAB
#P RRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFF
#P ABRRRQAV7F4U8OReD9LXUryySbxFIA6W90q5tRnK4XnD8BieCOmBg5ofCDQ7E3cWt38YkK3PkWueRG6qGZyMYyAy7eeDk4yAa9r8QW2mWqnU7q
#P 3WO6dPJtw+Mknua8rHZhGlNUVuztw+Gclzs81fxRq12Ib77PbhLd8FCgbPPJya9g0PxA/ipbVr20mbTApGBFkBsYBAHpXAS6Qlt4eErRSM07SM
#P 0afwBRlv5ivRvAmrwTadZw29s1ghiSPyZDuLt0ZlNfOZjUTp+1hG7TPaw8Zv3W9GSeHLGSwmu21XWbeW0clYVC4cDPGeOtdxPqA8P2umzWVjLe
#P RXb7XZQHK+gqpFc6XM00LSIRGfLdnHQ+grpdF07T7J3jtLwQhgGMRIx+VfPVc4qQ6NeSPby/BRjeUo3PLPjB8HND8ZSR679ie2v8KLmS1fY7qA
#P QMggqeo5xnCgZwMV4DqPwKnDN/Z2rRhmkO2O9iKqsfOMyJuy3T+EA8njpX3RcWa31rLaXC7o5B99eMV5R4h8P3GhTu1xEZLM8rcgYUD/b9P616
#P GVcTYhJQm+b13ODM8mpyn7SmrXPnbS/gJNZ6jYDxDqcbWV1L5YGlku+Np+Ys6gKAdvZs89K3de/Z90aK/wBOsNL1PUo5bhmMs9wqTJGgHHyqE6
#P nvn8K9CmvrS4vbOysopSbguLe9zhHkUcqF7r2zU8eozGeO6eSJJVts7GPRVk2lceuTX0ks5rL7B5Ectp7NnhXi34H3GgMlrpmqtq2qtG0/2NLQ
#P xs0a9Sp3tlvRep5xk4B8z1PSNQ0WdYNSsLqyndBIsdzC0bFSSNwDAHGQRn2Nfb9iHt9SnubuDdK0m1nXnBA/lg1yXiDwHpWp3UureJ7Z9UtVVu
#P VlcBDnK7dpBUYJGM4JxnpW+Ez6lVl7OquVk4jKJxjzU9T5AorvPiV4a0/R57e/0yym061up57f7DK5k8oxCPLBySTu8zoc4IPOCAODr3U76o8Z
#P pp2YUUUUxBRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQ
#P B9FfBC7sdO+H13eX0Yk8vVZBEmOr+VFgn2rb8QSar4lgilbT8yITIAwA5B7c9MV5/8P1udP8JWe3Y73k81zbqCflJKQ/MPXKE9+30r1G38FRKg
#P N7fXs9yfvOJSBn2FfN4rD82IlVPawycqcYo5q01nXjdNYGz3OzsuF6jeuD+HAz9K7jw/okVku0+ffagB92BvljPu/wDhVC18EiO/t2W8upY3bh
#P GfqPc16hpNtFGsSKqqo4wK4sTSXKethaMm9TEtdL1ISFxomnuM5w0x3fnXO+Ktd0yyl8q+j1DQr9xxcAmaI/j2r2AzW9vHguqH3PSuO8YaHZeI
#P rOSOeNJYyCAw6r+NcdKlSU7yiewoSULQZ5hb/EfxRoJtjDrCXVmQQbjeHjPf5h1Xj1rpNI+N8HiJZNK8QQrbJOrRC4QZXnjP4GvHNd8NXnhbUn
#P W1ldccpu5SVfQ+v41ltq8NwRDdweXOGY+UDiMk/wASkdDntXpPLMLVXPGOvkePUxdWm3GTPT9E0+TSfH8C3rAQ2qs6tu+QqwIDL2weK6jxHHod
#P /M0+m3tpdTquLm3ilVmTPfHcfSvMNP1q5uPDk1vcXG6ewaDyphyTBI+GQn2IB/Ou0vPhPpN34t+0T3k1jN54+SzUKrxlRhgexz1FYYjC04TU60
#P 7aWRnGLdPmgSaV4gvNDuE2kXVqpdjBKcjLLgsPfHSvVrc2epWcd9p217adSDG46joQw7e4rwWUTabrF3plw5ea0maIs3UgHg/iMGvQPBmrvp1+
#P kLEfZrw7HBP/AC1AJUj6gEH8K8fH4RyjzU37y1XmduAxFnyy1RT+I3ha6j0+LT9IydHv5lX7M8SyKspcEq+4H5eAV9CK+TfFejjw94m1fS1Evl
#P Wd1JFGZR8zRhjsY8DOVwcgYOcivv6+sE1SzudPkLeReoUJBwUPZgexB718n/FPwxZ6Z4akupfKGuLqQVreF2P2aDYytkE92WPk+oHfn6PhrNHj
#P KPs6j96J5OfYBUZe1prRnjNFFFfTnzgUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQ
#P AUUUUAFFFFABRRRQAUUUUAfQPw7t4r/wAM+DkhmheVJZUmUMCY8Tu2G9DgqcHsQe9e1pc6es7jzkZlJx83evk7wBql39h1jToziGKBryNkGHST
#P ciHBHYgjIOfujGOc3IrDXIL25jkvRG1sm/cWJV+hwD68151fC80m77np4XEclnY+3JPD0VprWhW7MiINNe8nY9FyGOSfyr5t8VfG+4sb2e00yP
#P asTFTKepA7ivRNF13xT4q+E01xqU5t4cfZoW24mkRcYXd/dzXhlz8Or+/lLlZCxYsSV61xwVLm5Z9D15uu4KUOpc0jx62t3TPq91eSgDJjRyBj
#P 14r1vwxrGjXCRNo99Op/itpHLhx9DXJeF/BV0uoyXIiaGaaLyZNuACncYr2/wR8PtP0nFwbSJWXndiuXGzopWid2XQrSd5nC/EDSlufDl1cFQt
#P xbKJEJHI5rwqdNNe7tpr2F1iz84U9OOCPbNfT3xDubC3sNQed444PLKEseOelfLbhbi1O0hxjoaeCbcLsnM4RU/dN64/4RnT/EsEWlCXWrG5sw
#P PIaQxlZyMY464bkCvePCp/4TDT4rgjyPF+jKsV7p0hwZVXtjscd/avk7T9PmF3L5TrbrEVkadshosHt716V4H1G98G+I9O8UDz2tnuRDezTTbm
#P cP3Ze3XIq8ywirUfd+Jbf5HNhK0r8jWjNb4jSxx/ES8ljYqk0cTHIwQQgBBHrkVq6TKfs00u/5oozKpHquGH8q6L9oDwhHdWtv4x01Mj5Vu9nI
#P Kn7kn9DXB+HL/wA/T7lWYDFtLjn/AGDXk03HEUadWHowcXQrODPe473Nsh3nBYgEr74H8xXnOs6HpGr/ABGL6xe2iwHbJFZPGv8ApLyR4YMT94
#P Hng10drqoXSEt2eWOVJVUxTcspMyjr3rkdS0K38QeMrC2v9Y+zQotu624A3zsNxABP0FLIcL9Xxkrdf8ztzZqeEuz4/orb8Z2FtpXjDxBYWcfl
#P 2lpqFxBCm4ttRZGCjJ5OAB1rEr7o+FCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKA
#P CiiigAooooAKKKKACiiigC7pOqT6LqMF9bbDNCTgSLuVgQQQR6EEj154wa9r8Dato/jJ51mzZPbgNNHLIpGwkjKHgtjAycDBYDvXg9ekfBvRV1
#P jWdWSaOT7KLEqzqDtDmRCqk9idpPvtPpXPiYKVNs6sJUcKi7H1Brfi7wf/Z2n6JBrSWkESBYlKEgt6nHvVzwfDa6tG0OQGVyFc/dkHqDXGeCfC
#P Wl20xm1G2inYuQDIAenYV7jaWul3FgkNpCkBjAKBBjFfMYhKntufa4Sqqjs0ZH9hC1mGIxuWo9W1yWwhEOduR2rcnvDbqY58FscNmvNfFt1nLE
#P nvXHD95LU9CbVON0ecfFTxEL2RNK3ZUqJJPx6ZrySF3sJ2gOWj5257r3FbfiS5d9Vl1AnfCWMbf7v/1qyrxRNbLu4dRvRx/GtfQUafLFI+crzd
#P SpcsG3SfRrmSO4VAZ0QOw5A54PtWzNqNzqGj3UdwAZsBXZPuShOjj3/wAKd4S1XQPsM0equbN4VEqSNGXSQ5wePXFGt6/pupajaQaS7SWwwJJW
#P TZnrwB6VVpP3bEXUFfmPefgtr8PxE+G914f1A7ru2ha2lVurRn7jfy/KvGNKsrm0vLnRzEDdrK9oI2bbuYNgrk9MgH86zvAnjh/h/wCMdLvgxF
#P jPEIblR/EhJH6YzXXXIj8Q+Nr+9ltnnspM3MsUDhZRuIHmIO+MA/jXmQwbw1efKvcl7y9eps60a0Y33Wj9DsA0SPZW8M8oilm3G2mH7xNshbaT
#P 35YVzHiHTJdWv/E2rR6unl+HIZbiCzA5YwRnaWPB2lgRwatz6zNFrFzdXdzLcJoUG9TNGEcydgwHU7sc+1eb+PZNW8F6Ha3j6wNQfxLa3FvFNb
#P uPLjiynmBgVO/cJGXqNvUc115Xhn7V1GZZtiEqPJ3PGLi4mu55bi4leaeZi8kkjFmdickknkknvUdFFfQnyoUUUUAFFFFABRRRQAUUUUAFFFFA
#P BRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFeqfDnWD4f0FmtbGWbUr26J74eJFAXjpgM0
#P gyO+fSvK69s0vULaXwhpF1YwQwy+QsEiQsCVdCVYtgDBYgOQefnHXOTlWV4M2w8lGabOktvEfiqZ91nbxWkKnPlzkde9btr478VQssckFmc/8A
#P LRHIxXHadZatcuJURpD6Mc1qPbah5oE8bKo7YwK8Ktyt7H1OHlZaM9ds/F7Xmlwtfsn2iMYZlPFea+N/HCvm2s1EsjA5I6L/AI1zWt6+9pB9kt
#P nG4DEhHRK48yxwsUmZvLY53qfmU1nQw6T5jWvinKPKTNexxyukj7op/mIbjY/+BrMaUw7oQd0ByUHXY3pTL0x3CTDzlaaPlH/vr71HoNjNez7i
#P rC2AwxPT6V6ajyxuedGbcrGlbyS21swksobmNLZyyycDae49xVfQotrxYGFSMsT+dQeJ5Wkv7W0iJG87TjvUwuhZadf3CE7S3lJVuN4IwlUXM/
#P Il1eBbgeWQCQnB/DNdfY6ysGg6dcTQ20zxQxqmZCsyk5RhgckcA1x6yiZLSYH5ZIVb8cYP8qtafd2duLXVddlnj0e3k8uGOBVM1wQckIpIBAzk
#P kkAcDOSAU6XP7nYI1Y0nzs62ytXvNOWNtX/s14w9/LdyIZA6wrkjjklQGJHU15T4u8U/25BpenW01w+l6Yj+T9oREcySNukbC5wCQoxuP3c8ZI
#P re1rxd4etba+Xw7Lrcr3ayR+TqUUaRxrIhV2BRyS2DgDjrknjB85rso0/Zxsefi8T7aV+gUUUVqcYUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAU
#P UUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFep/DvULaHwzKJI3JtL8mdmUbNs0ahOfUGF88dx17e
#P WV6h8PNVsdD8AeNpdTtGmhvntoLbIwHlUSk7T6ruUnHTcPUUmrqxUXZpnUweLBZXAZZVVfY1L4h+I5+wPHHKhnYcMO1eM6WZL7ULS0eVgs0gTg
#P +pxWzf6HHCk22d1niz8kg4cZ7H1rzng4qV2exDHNxsiZdfUBxLmR25Po2aqpJd6hmKFWKZwGPYVW0qzWeb5ucGu8s7aK3h2oq5I7CpqVI0tIo3
#P p05VdZGXo/h4Q4kuSHPoa6iNFjhIVAEUcADjNV4UkkZAB1OK6KbSnt9O3uOSM1wzquUtTsjTSVkjyXUJS/iS2OejZFQ3EzTeFoypOFmO4e9Ra7
#P L9k1yGQjCrycemeaIFxb6hp+QVkXzoj2JX0/CvahH3EeBVm+eUS74em+16aIj8z27/d77Tz/ADrY+Ntxp11rHhuXS444rU6JCPLQY2MJZQwPvk
#P Vy3hu5FpfYc7FlHlsT29DXT6jp7+JLBdMEsaXUMrS2plcqhdhh48k7V34U7j3QDIBJrSLSk/MiSc6foeZ0VJPBLazyQTxvFNExR45FKsjA4IIP
#P Qg9qjrQ5AooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooA
#P KKKKACuq8XxwaPNFoFnJvj07IuJFkLrNckASuuQPl+UKOBwozzkmH4eo0nj7wqiffbVLUD6+ctZ+vW1za6xqEF4GF1FO6yBuu4Mc0XANAk8vXN
#P PcnGJ0/9CFel63bxs5jdeZCQD6HJryzTc/b7Yr94SKR9c17bqlkJ3bIBKOT+Oa5sRLlszrw8W1oee2Fr5F2QcjB7110KEFcZ+lRzafC85YfK5P
#P Jrc0+3SFAfvH1NeVXkpO57uGi7WY+wt3e7t07ls4xXYeIttto5Y8Z+UVl6DaG5vZLvHyxjA+tWfFN5HdxRWUbbnjO5h6elce8tDu5bRPE/Fmmv
#P MouVBLIcHiuQjuZYJI2DHKHK+1e0zWCSo6OuQc5rgdV8JlZmaHOw9j2r2sNiYtcrPAxeElzc8TGb7NqCtIsq28/Uo3Qn2NX9NudUbfHFbyXAiX
#P cxRd+F9TjtTIPC0xPJxXT+G9KvNJvY7i1lkikU/eU4/wD1/St5Vqa6mEcNWeyMe88R2Oo2qWmq273Ua7Qki4W4hCknakhBIX5m+U5XnOM4I57W
#P 9INiY7u3huV0u7Z/sr3C4chcZUnoSNy8jg5B46D6Dg8E6F4zYvqWmxWl2cf6RYny959WTofwpvx/8IarfaL4Js9E0u/1JLCO5SRrW1aQoCIQpb
#P YOM7T19DVUsTTqe6nqZ1sHVhHnkj5oorck8F+JISRJ4e1ZCOzWUg/9lpqeDvEUhATQNVYnstnIf6Vvc5LMxaKu6po2paHOlvqmn3djO6CRY7qF
#P omZSSAwDAHGQRn2NUqBBRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUA
#P FFdTpfw28WawiSW2hXaQSQi4jnulFvFJGcYKvIVVs7gQASSORwDXc6R8IbHTJml17UY70xv8ttYllicAqQWkYBiD8wKqoPQhh0qJVIx3ZpGlOW
#P yON+Fdjc3fxC8OywQs8djfQXtw44WKGORWd2J4AAH4kgDJIB634safd+MPG2pavYaatraTsAu91BkxxvI9T1ruLiWSSFraxsYbW0aQy+RaQLDH
#P vIA3bVAGcADPsKzl0ts77mRUB7HLH8hXNLEpO6OhYWVrHBeGPBUlnqUV1dPHIIFMuxDkAjpk/WvS/Dmntq0xUsASf4u9KsdqIvs9v57GQjzHML
#P DPsB6VteHtONnqMBRLhjIwDZiYAD61w4nEc8T08HhZRmlbQ5nWdJayvmtyATnqKfLCtpCpJ68AV0fiSNLjUJJAQDvI57AVQ0Kxm17UftsVu09p
#P YuBGBgLJIPc9hXIvejc9R0+SdkdvZaamheHIt8Ze4k+baOpJrhYQbLWTPOA7TsQ6kZ2iu7k0jXtRy1zqEFru42QIZCo+pwKrW3w1tJJS1zJd3Z
#P P3jLJtH5CueMlHdnc4OSSRgX2lWJk37kCtySGxisK+8MLIS9tcROp6AsAa9htfh7odnHvk0+zSMDcXkGQB7knFc7rfizwPoUpgt4bbULgD7lpA
#P pQH3kPH5VrTu37plVhTj8R5g+hNaj95t/OpFgitEDzuscfYk/5zVzWviDqGpFYdPsbHS7ZjjNvEDJj/fIz+QrlxHNcSJNcbjPhn3zEsWB6YFdC
#P g/tHDOUU/cOij8Zy2SOLC2Xy1BPnzttH4DqaoXeu+I9bQi91W6SLGQkbGJMf7o5NNttNlmYpEjMyICWYAlc9yeiD61Rvtf0vR5Xgic6neMAPKt
#P m+TPo0nU/RRXRTg18KsYVKnSRLbaHJcyOqKzurZYufujHUk8D8TV/SPC66vcrBpqXGo3CcP9kbbEn1lbj8hUOg6ZqPjC9jGqMIbBG3LZwjbGv1
#P Hc+5zX0v4RsbDR7OOCCGNFUcADisq2LVDS92VQwfttWrI81tPgj4qvdPeF9WsLe2kxvtJ/Mu42wQRuVxtOCAenUVTvP2bTcpM+o6fpdxLKUDXG
#P ku1nLHjH3I8GLkDB+TnJPXmvpWxuomVTxntWkohkA4zmuFZxVUr20PSnk+HmrNH51ePPgT4t8DJLdtZnUdIQFjeWiljGo3HMkf3kwq5J5QZA3G
#P vMq/VyXTo3RihGf7pr52+MH7NOk6/p0+o+EbCDTNfi+f7LF+7t7sAAbAv3Y244IwCSd3Xcvq4bNqVV8s9GeFjcjqUk50tV+J8WUVf1vRNQ8Oar
#P d6VqtpJaahaPslhkHKn+RBBBBHBBBBINUK9bc8Fq2jCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiii
#P gArrvBvwz8SeO0kn0ixDWMMywzXk0ixxRE+5OWwOSEDEAjjkZ7D4N/ByTxtOms60rweGoH4GSrXrA8op6hAeGYf7o5yV+rmltYLWO2t444baFR
#P HHEihURQMBVA4AA4AFcWJxkaOi1Z34TAyr+89EeCaZ+z/4d0iygm1vUL3UL1HWSVLciG2IwMx8guwzuG4FCQRwprsfC2pab4cv5rXTtPgsLWS1
#P g2i0QRGQBTjew+ZyMnliTyeeTWtr18srNEoO0ZFcn/Zk7rZTjC7YTCfUlGIH6EVxxxE60W2z0nhKdF6I6q/S21B/MMjep3EtTbfQzeSBIHwvqI
#P hn8zVXRNNubm5UDLKDz6V6TaWKWcAVfvY5NYzm+rNoQUuhgWvhGythun3St1w7ZFakdnBGoSKJEX0CgVakiZiASDSeUyKexrknUkz0KVJLWxFs
#P jhQ8AY9Kw9U1xIoZEDEZBya0ryXykYOc1wniXV7WO2m/cu5AIz2J7frWMYym9zrlONNXOclt5NYl8vlbfJBYHlhmu60W0+x2cVtCixxIMKi8AV
#P zXh3UklaMPbx5VRkLWjr/xC03QUeK1Vbi8QgEE4SMnpuI7+wrq9lN+6jijVinzyO08210y2e4vLmOGFBlnkOB/9euF1/4x29oxt9EtxPOGCrJc
#P KQD7qnU/U4FeZ6z4kuvEd2Zrm5kkjydiKBuUf7K9FHueazhGDGkYCEfewhOWOP4m6t9BxW9PCU4az3OetjZvSGxe1TxTrXii7LX91NONzEQA8R
#P j12j5f1NZsNs9uC8jo0mN+Y/mIyOBwMA1tWGi3F5E7Ls+zwou6VmEcEQI4DN0z7DJrsPD3gyfVyF0vTTfRlQpuLtTbWQIHVUHzyfU4zXRKMUrv
#P RGC55+Zxml6Pe6gpWC3wY490kpYBF92c/KtMn1XR9Jd4YpX1e9I2lLX5Yg3oZDy3/AePeva4/gRea3HF/b2tyXEMY+S0tl8mBPYKAP1rprH4Ma
#P RosY+zWcSEDG4DJ/OuOeNoU/h1Z2UsvrVd9EfNI0PxP4vjAuFFnpq9IIRsTH06sfrmuh0j4bxWsYEcZEmOX7mvoiPwtDaYzDkD1FUdV0YW6mS2
#P jz3IFckswnN22R2PLI013PNtG0YaTgtxjvXZWWpKFG1uKwNSlMasGUiudi177NOUbO2hw9puZp+y0Pb9Lvg4ADfSujtbwgAeleL6P4lKEfN3rv
#P NM1+OdVBbk159Wk1senQqqR6Fb3QI7Us8iuuMDNc/DfgAYPHFXVvA+McZrFXudPKmeZ/Gj4O6d8UtLEsXl2niK0Qi1vSOGHXypMclCc89VJyM5
#P ZW+Bbm2nsrma2uYZILmBzHJFKpV0YHBUg8ggjBBr9RWJwea+X/2pvhvHPaL44sV2zweXbX8aqgDoTtSUnglgSqH7xIK9Apz9LlOPc/3NT5Hyee
#P 5ao3xFP5/5nyrRRRXvnyoUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABXq3wk+Er+MZk1fWEeLw9C3C5KteMDy
#P qnqEB4Zh9BzkrT+EPw2HjfVJbzUop18P2PMrr8qzy8YhDZBHByxXJAAHyllNfS019BYwRxRJFFDEojjjjUKqKBgKAOAAOMVx4rEci5Y7ndg8Mq
#P j557GrJcx2sEVvAiQW8KCOOKNQqIoGAoA4AA4xWdcXwYFV6+1c5d64HckuAPrUUGq7iAg3NXicjkz6NVIxWhsxwKzl3BYn1py232i3niH3onEy
#P H/ZxtcfyP4GmWDzX8gVe/U+ldR9kW2s/LtwPPxkMe7eh9j0/GulLkRyVJuTOg0Tw4lhaKWYb2GSRV64tvkwD0rM0DWo7u1jj5XA+UHquOCp9xW
#P jcXCgYB/WuKpJ3PSoxi4pooy7YeT1rK1HWorSPc5b2CjOT6UavqQgjY7hkAk557Zrgr9pdVv2V4o2eIAIs5bbbZGdxUfekPGOwApQW7ZFWryaI
#P 6HTLhvE93dxxTGCK03maR4/kRVTJJbPrxil8O+EbeTw8uu6nZjUbuS8ihjt5/wDVpGWGW2/xH0zVDVtIltdCbQoJJoLMQx32sXUS/MiOcRR/Tk
#P M31ruvhz9q1bwVc2WpnzpLWXyWdD8zMjdfr0IrgxtSdGmqsB4d+1lyzOV8V+CNFTUNas7PTb7RElt2ktb8Tf6MzcZJXqoBPPtzXy/aTxy3LB2/
#P eROeQQUxjHA/iOe9fcl6zajaS2V+8c0wtpoCkgCmfdgD8CAK+G4/D99o+vXml6jbTQXNuSGiIxgZ6sT0GO9elk+MeJpyvujmzGj7Npx2NnT4Gn
#P JjiG1CADkl2c+gHVj7dK6rSdDae78iC3a8uygQwI+IoT3aWQdT/sL68mp/C+hjVmQI8kVoV2NOPldh3WP+6vv1PNe2eHNKsdKs4oLWBY0QYUCu
#P vEYmNLRasWHwzqrXYqeE/h1bW5iuNWdb+4XlI2TbBDx0SPoD7nmvSodkWAqhccDArHW4CEDOKtx3KMfvc14devUqO8mfQYejSpK0Uaq3bIcqeR
#P VhL8sPmXg1kB89DTjciNck9K5tVsdtzTkkV1OBgVQuVRRnisO91woWCsAK5668SSxsf3nH1quRsxlJdSXxbpNlcws+5Ypcdu9eDeId2n3hR8lS
#P eGHQ16F4q8SKbVyXBYjrmvINQ1VZdwZ94PqelephYs8XGNdDZ0/WTEyjdx9a7nSNd+58+PxrxH+1IreUKxx75rpNJ1wHaFdWA9DXTUoXWxz0K/
#P K7Nn0Vpmu74wGbOPeugttR3gFWx7ZrxbSNb3KpVsY6jNdtp+rb1HPNeTVp8rPaoVuZHpMGoBlKN1qlr+j6d4g0m50zVLaK7sLtdk0MnRh1+oII
#P BBHIIBGCK56HUQcNux+NbdpfrKpGR071FFunUUkXiIqpTcHsz87PEmkf8I/4i1fSPO8/+z7ua187bt8zY5XdtycZxnGTWZXpfx18J3Hhn4hapc
#P G3uF07VpWvLaeXBEpfDSgEcfK7MMHkDbnOQT5pX3cJc0VJdT80qRcJuL6BRRRVEBRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFF
#P ABRRV7RdKm13WdO0u3eNLi/uI7aNpSQis7BQSQCcZPYGgD6i+Hmnp4U+HOj248sXF9H/AGhM8bsQ5lAKHnoRH5akDjKnr1Ofquts0jKr8Cr2uG
#P LR7S30y2eR7eyhjtomkILFEUKMkADOB6CuGu7kDcTXkVXzyue5h/cgkWJ9Sd3BJ4FdZoa74kBI82Tkn0FeYSX6pMpZu+a7DwvqyyHzg+QTihQ0
#P KnU1seuafClvGFToB1FaQuMYwcmucsdRBhzkYxTpdYQHA6+1c802aQ1LtxOdNu/tse427EG4ReSMdJAPUdx3H0rSl8RR+SWDguACcHIIPQg+hF
#P c4dVUj6c1zmoXRgzbwHJO5oFPT1aIfXll98jvSjBTXK9zf2rprQ3bnXTdyzOBlIyqhO8jseFH5Z+gNZeqTNo2mPHGGkvJZAWuTJ999m9jj0OQA
#P RxXM6f4iMbNJHGskkE8VyFboygOMn2y2D6ZpbW+T7bBPqHmLBDIp2ST+YFiUgiJT78AD3rOVC2jOeNfmlc7bWPEWtSeINYjtNOu5LG4kihnW3d
#P FEojhUGIlj0B64o0Lx9qul2FvMiATWNxLcTWyjKzM7fNn6IcAeopuuadqPhqxt54rezmvbuWeW8S5i81ElVVkJHodrfpWRrGmPpFgfEltOY7OQ
#P QvdQDOYHkXIZT3U/oeKzmoTjytaHR70He56RZeIk8W2N39gZZ7jTDcXMUrqcpslXysn0ZGYYPpXmfx0EV149tjFtAksYWlC/xnLYz68YqCz+IG
#P nabEzza1KIJyJJIkckM3XJXua4rWPFLeLteudWYFEl2rHGf4EUYUfl+ppYbDyhUckuVJG1TERnTUXuej+GLlIIo1ACjvXf2upCFR8wOfSvG9Fv
#P Nm3LHHYV2+naqrRhZCM0qsLu5pRq2Vjuo9X8xscjjrRNrX2Yby3HvXMfb40TPIPrmqt1qkE0MkfmDLDA56GuV0k3qd8a1lc7KDxnbSS+Qs8ZmH
#P BXcMii91xgp3OFA5IzXzPqN3caffTI8bsdxxKnU10ei+Ir17BUuZmIzhQ/3sVrLCcuqIp45ydpI7/V/FQQsVc8Zrhr/wAVzyOf3mBn1rP1PU0P
#P O4Vw+r6xJJILe2UvM/Hy1vQw/MY1cT2NvVvEoLbZJgxPbNcnf6ugy+Pyq3beEL8xm4uEzIQDtJ6Uy40BmXEnH0rvjClBpJnnVfaTV7HN3eprM6
#P kZx3rVskubUJdW7Fo+pFc1qdqbK6aMnoeD610nhPUN+bST7rdM121YKMOaJ51Kq3U5Gd1petuNrDI3DOK7rRfEYYqCxzxwa4KDSC6bYjtlByno
#P fapLaeSB8EFWHBB7GvFqRjNaHsUakobnt1tf+aoYNwa3tHumM+D0rybRNcIASRhivRPD96kkqkHmvPnTsevCtzxucT+0p4Rv9f8ADOm6xYxyTj
#P RXlaeGNMkQyBd0vXOEMYyADwxJwFNfJ1foTqUdrqNjc2N1H5tpcxPBNHuK70cFWXIORkE9Oa+I/iB8PdU+Hmrizvl820nBe0vUXCXCDr9GGRuX
#P qMjqCCfpctrqpSUeqPjs1w0qdV1OjOSooor0TygooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigArs/hNpX9sfEXw/B53k+TObv
#P dt3Z8lWm24yOvl7c9s55xiuMr0D4KOU+JOlMOohu//AEllqZ/CyofEj1LxPeB7qUbsDPNcNqt6ApCngc1r67dl7qds5yxrnvsbXhyQdua8qSsz
#P 2oaowLyWQjzCTg+tWPDniMabcNHIT5Mp/I07xBCIYlAGNtce8mDXVRhzI56z5GfQ9nru3SWdGySBgirGnag0ke93yT615j4N1Zp9Ols5mJ2D5G
#P 9vSuhj1RYDsL4Nc9WnZmlCb3O7kvMDORisTU77zYyuSH3AqQeQRzkfTrWFP4igjjJeUcDpWLca28toZkZVEjERl8jKryx/HpUU6Lcrm9Sqkij4
#P j1OeW/lntpWhQ5LGFwMzdGPsCe1TaXqNpHJead4maWSOYKY7u2cMYHA646MOeRWSt4MvJGIySHGwjdtBPf6Z61r2FikgRfLln0xJl5MY37nX7o
#P A65212vTSxywWt0ekr4t1W4tkthr+g6rZbdpnluDbyMMY+YHnOOD61max4v0m2ikk1XVotXl3iSLSbHItUYKFUu55YAAcCvOdf8NLAY4NMSW4m
#P jz9olB+UN/cUd8dzVaw8OpNBDLly4y7hgAhAIGBzkn2rJUKS95Gv1io3ymw2q3viLV59UvoYWSXGEMYCbOmAB0AHpWpLpUmmxGbTwbm2XJMY++
#P ijuD/EtJbWpXelmU8xnYm3jUbVX/YY9D14rYgaGKMyWgWRFLeXEXO8AjOQo6Ed6yqVOnQ2pwujAg8VQKo3F4yK2bHxZDKwxc7sds81dl8Nadrk
#P hlRUSb5AS/yrISPXsTg1hXvw+RXIUSQuOq9waw5qL30NlGotjpD4o3fL5mBjuapv4gRmwki5PvXJXngrU448wy+aPc4NYkvh7V7clvLbI9Gpxo
#P UpbSL9rUjujvZtTEgLM361Rn1qKFSwYZHQ55ri2tNXB2tHLg1u6J4MvNRZWuHYKf4U5NN0YR3kOFSUnZRK82oXmsXAgtULZOOK77QvDltoMAmk
#P HmXsgyWcdPpWxo3hyw0GDdsHmYzz1qnqOoI8hwM9ulc9Stf3aex006VtZbjdQv1ht2RQNzVgBWkVi2OasXJLkMfypjnZGcVmm0VNXVjzvxjbBZ
#P klXuMGsTSpzb3kbr1Brq/E4Ets/HKnNc3c6VLp9vpt45+S9RpEP0cr/SvcoPnpWZ85il7LEJo9r8P7byJCf4hW3rfhtryw+3QL/pcIxIB/y0Hr
#P 9a4rwbfZs4G3c4r2fw44vYJE4ORXgYi8JM+gwqVSJ5JGZI9pXIx1zXc+GtXaNAWOCBV3VfBmJZJYE4c5Kg1Rj8PXFsuVVsDrWLnGSOmMJU9Dvt
#P O1P7VGc9T0rN+K3g+48d/DO9trQStfWMgv7eFMnzXjVgUwFJYlGcKBjLbecZo8MQlJwJgcCvR7U/ZpSBgRvRQxHsKqaLr4dYihKD3sfm/RXY/F
#P fQf+Ea+I3iTTlS3jiW7aaKO2G2OOKXEkagYGMI6jAGARgZHNcdX1yd1dHwUouLafQKKKKYgooooAKKKKACiiigAooooAKKKKACiiigAooooAKK
#P KKACu9+DGR8RNOIGSLe8P/AJKy1wVei/AyMS/E7SUOAGgvBz/16TVMvhZUPiRt3fmXVw6r1dsCtRbVYI9gAwnH1NT6ZpRfUgSpxGzEmpb6Pymd
#P R6mvLm9bHtU9jzrxS5Z2HbNcTIfmxXd+JIQSW9a4edMOcV2YfY48WmdJ4QuVidt+SocBvoRipvEkdzYXjxOx25yj54ZexrE0OcQ3Rjc4SZSufQ
#P 9R+or1lLK317SrJriFZCFDAnqD3FFW0ZXZnRk+U8z0rTLvVrpAwdbfOXlb7qqOpra1J4pHESlUhVPlOT+7U9FPvxn8a6jXJo7O0SJFVNxGABwq
#P jk8fkK5Cbc4AwzBmAdRxjPQZ96lT5tbGtmyG0SW6lIiWQ3VwSjKAAGXGcfXjNdfo8BEsQtWkW7vFIgWUAYQA5b/ePIWuf0bTWluA85cQbDI0ob
#P lVDYP4k4UfWuqtoJJLgzgFJ2K7fL/5ZgfdA/3eOamcktWdFKNzYtI7eG3C7FAHHTv/AI1kXlhH9oaWBVEhzlSPlf8AwPvXWS6Rc6qkV9EoQzHZ
#P cR9Nk2M5/wB1xyPfdSN4VnckeYAK4OZwk22dkocy91HFtOhk/esPMJAYyLg424wQO3vVpWlacXLsYrraiJKgCoUI2kuMcgjuK2r7wVcXIDRufN
#P ThXXqPb3rmbm1vNH3W18gBKssczk7D9PQ+1aKUZbEqMobmza3PlTKGTybmAgROjF45SCd21jwQFPFdHp2opJss79ZCyhmSRmAbHUY/D+E1ylo0
#P YtWjWN7i1Rm228knByMAYHQg85HpU9oz28S7ZJZo1xMcoBIpxtZhn7wxWNSmmbQnZnYXMbWsbFlE1sAD5iDlQem4dvqOKxbhY5c7ApB6VDb6m2
#P fNtpGcjK7AcsuD93PYY5xzV+1lsr2ZGANvOJAOF/H506Y91rncWkdkaik9S1p/hh3QTSwZB5C1sw6ZcxELFAkUY6nvWvpeoxtF87IQB95GyP8A
#P 61XZLlAPTNc0pvZnZCnG10cteaS7g7ieax30OGHLytjFdDfXDvKcH5RXN67egHYpGQOaqLfQiaSRzup7RKQn3c8VSmYiLHFE828jHJqOdyYSQR
#P gda6Yo5pHLa8P9El9a774leBX074WeAb5YgJViaOXHUGTLrn864uGGPUtWtrW4k8uzQma5k2lvLhQFnbABJwoPSvYfEXxv8GfEHw/H4TsbHV7a
#P 6mMaWT3FvH5YlXGxTskYjcQF6dW5wMmvaw6agfNYyadQ8Z8FX20NAzEYPGe1e4eCdR8u6RCeG75rwNFGn687x5WOX5wD2z2/PNelaFqZgmgkVu
#P hBrzMwpXbsevl1ayR9AQ7ZWAq7/Z0ZTJUGuX0TVPtCIxPUV2sJV4R9K8CUXFn01O0o3Oee2WGUkLjHpWvBciaFST8wqrfoUfPrWd9p8vo2Kq1y
#P b2uj5w/aU8PtY+NLbXFEhg1m3Us7OpHnRAIyqByAE8o89Sxwew8Yr6c/aMtra58D6VevHm8t9SEMUm4/KkkTlxjODkxR8kZ+Xjqc/OWj6JqOv3
#P gtNMs5bqfALCNeEUsF3MeirlgCxIAzya+yws+ajFs+Ax9PkxM4ruUKK9z8GfB3Too4bnXUk1C6ZMtZq5igiJDDazKd0hGVOVKAEEZcc16PLo/h
#P vS7SGN9B8PRxwoI136bC7EAY5ZgWY+pJJPeonjaUXZamtLK69SPNayPkWivqLVbPwXrti1jcaDpEaNkrPY26WsyNtIDB4wM4zna2VyBkHFed+K
#P fgsPJ+2+DrqfUoxkyadcFPtMahM7lYYEuSG+VVDcqAG5Iqni6dR22Ir5dXoq7V0eQ0UUV1HCFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFerfs/
#P 6HPqPjhtQQyJBpttIzOIyys0qmJULdFJDuw658s8dSPKa+h/2abS5js9buDHi1u7q3jSTcOXiV2YY68CVPz9jWdZ2gzWjG80jsr/AE6PTJrgLj
#P LMfw7VxGpsTO5967rxNcAXM3PevP8AUG3SE56mvIk9T3KZxfiReK4WdPnP1rv9ej3pkdq4uSIeZz1rsw8rHJiUU7hDBJHg4OAePWvafAVwNQ0G
#P ByB5iMVP1rx65QyS/QV6R8PLz+z9CvnPBhfeP++f8a1q+9Gxywi1Iq+JLtZdRudp/dRtt46BVP8AUmsyKF3kCuGMikvId/BAGSPqB0qncTeY6t
#P /fw7Lnt6VraJB5syyFUkUYdhuzlskKn54P0FQlaKRtFm9p+lvMyQrEUfIeUZzj+4n4Dk+5r0HRtFigCsy5PHWqmkWkdlbBpGDSNlnP95jyT+da
#P LaqkQ+Q8V51ebb0PTopHT+VBbtAXKpBdEW0rHtk/u2/B/wBCa5S5uZUv/Kdii52sp6gg4I/SotT1UXdi0DO2GG0/41i6vqT3DW2ps3zXK7JwOM
#P ToAG/MYb8TURjzx13Npz5JaHq9hf2X2NYhGnTv61U1HQbLVYHjkjV0cYKnkVw2nattQZb5vrW7a680Y+9n2rjlGUZXR2U5QmrM5HX/AABfaCWu
#P 9GLSRIwcQtyy4/un+lcfHdJeRPE5eC4Rvn3NgBvQr1GfUcV7nFrkVyhR1yDXC+MvC9jfq13CDHcDkSJwQf611UMTd8tQxr4ey5qZyMl6n2j9+s
#P 6SyKMTKQpXHBHAw1WWupIoQxHmID5azQjaMjpuXqDiuQu21DRZSs4aW3bIaTqpXrjHY5HarGn6uk90kkLypKFA2tzu9SP/AK9d0qN1ocMK2tmd
#P lb6jc20nmRyu6oNgZCF3AjIz6961LXxMxkUOWLORjHHGOuOlcJJcH7QFeKWOUZxMg5LdeR06Vbj3uN2yOZV6NHkMD67f8K450FbU6oVmndM9Li
#P 1GK5HysDjqO/5VzWp7bqWQock/gfyrLguWcZjlDFf4COR/WpG1dgf3ueP4XG4fn1rnVNo6HWutSrPEIiAfvVnahKIoeuK15Xiu1DoSGPryPpVW
#P HSBq+pWVi8qwi6nSHzX6JuOM1tTi3JIyq1UoNnEazqF5olioguDBPqkciShVIc2+QvDf3XIdTjkhMHgkHja1fEOuTeINSe6kMiwIPKtoGfcLeE
#P E7IwQAOM8nAySSeSayq+hhHlVj5KpLmk2eo+KRBqcFlrtnLbyR3qCeUW+VWCYgGaLaeRtcnAPYqQSCCb2j3Qlt0IPTA4rB+HV1aahp2s+HLyYR
#P 3FyFutOMspCGdcholXGN0ikckjJiVeSVFSaHcG2uHgYkDPANcGJp6WPSwVWx7V4W1XCojN0r1bSb9ZYguQePWvnvRr7yplOeGr1nw9fEKnOARX
#P zuIhZ3Pq8HXvGzO1vh5sR45HSuaZf3oQ5yDW01wWiGDk1jPIPti+5xWUEdDep0vh/UIdJlF1O4jt0RvMc9FGK878QeLbvxpqTtlo9NRiIYh3Hq
#P fWu5utM+36Zd2o/5bxMoHvg4/WvNbC3MEYRVLSsQqqOpY9vzrvo4mTp+yR51TCw9q6si1cXUdhZ3U3nQ2traR+Zc3c+fLt0zgEgcsSSAFGSxIA
#P BJArzyX4ifCjUrXGqDxxPeEcyxx26Kp9l83pXDfFzxquu6r/YunTudH01yrlJVeK8uQWDTgrwVwdqcn5QWG3ewrzavaw+CjGN57nz+NzOc5uNN
#P 2ij1uyht9Xjv7vwtdXd5a2R3y2l5Gsd1HGcfvNqswZMnBIPBxkDcudPRfEckUiMjkMvOQa8f0bWb/wAPapbanply9tfWzbo5Uxxxggg8EEEgg5
#P BBIIIJFekyavp/iGD+2tMhjs7ledR01CdsLEgebFnkxMTjHJQnBzlWacRhUveiVg8e2+SoaPjXwSvjIT6xosIGu8vcWcY/4/R1LoP+evqB9/qP
#P m+/4vXvmg6i8TQyxsVdCCCD0xXB/FvSBb+IRrUIxBrW6dxn7twD+9HLEnJIfOAP3mAPlqsHiHP3JbmeY4VQ/ew2Z5/RRRXeeUFFFFABRRRQAUU
#P UUAFFFFABRRRQAV9bfBfTE0j4f6ZMbaS3nmhmvJvM3AuzuVR8HoDGkeMcEYPfJ+Sa+z/DzvaeA7COeN4riHT7W3eOQFWRlhUMpB5BB4xXPiXaF
#P jqwivM4/XbgyTvznmuXuTkk1qahLmRs8isW4cKOa8t7nsx0MDV/mQjtXJSREkkDiuo1NuDWCON3rXTTOatqZiRl2ziuh0e58vTdStycCQxDP4n
#P NYyLtc+9dd/wAIzcWPg6HXZUKxXt15MQI+8FUkn862bOU50bJZGyVjHBBxnGO9dboEW2/jUhVMKiWUDgb2Hygf7q4/EmuZsoxJdgt80S8tkdVX
#P nH49K6rT4mso5HkP72Ri7kdyT/kUpOyKR0d5qJI2g8dMCs9r/n7361gS6pvkKqeas24eYggHPeuKcbHfSnsbT3YdScnGKis5vt8d7phI3zKZ4C
#P e0sYJx/wACXI+uKd/ZN0YtwR8euKpW9tNa3kVwh2zQOroSOjA5H8qik9Tar3ZUtdVLYG5s9K1YNVKYGT+JrqLz4fW13OdQtH2W1+BcxLj7m/lk
#P /wCAtlfwrGuvBd/BnylLgd6zqyjzG1KEuW6LFrrwRhk8Vcn15ZIioAyf1rlptJv7c/PBID/u1La2k7OokDLzjmseSL1Ruqk1pYmmxdMy+WrKeC
#P CMisifwxaud8ObebnDRnGK7M29rbwZON2KxridWcAYA9a0hWmtmZyowk9TnE0i708ceXcxg5VGJGD0z9akW5jgYNIklvIAASF3c+oPYVtoNwPO
#P acYxtwcEHsRWjr83xEOjbSJkmQyIGfZKF43dyPUEc1EJEU4Fw8R/6afMhqe40uGQ7490L9ihIqA6Vc4B+0LKB2lH9apcr6mclJDZ2ZUD+UAp/w
#P CWtucg/UVAtxcG11DU45JfI0aH7SZI0DFJSypDkNxjzWXPsDwelTw+Htbvob2Wy06Zo7GMz3E8bfu4UGSWZjwAACcnpXMeMNfRbCLw/Y3Udzbr
#P It1ezrGp826AdQFfnciI5AIwCzOfmGw12UKV3c4MVX5YNM4uiiivSPFJba5ms7iG5tppIbiFxJHLGxVkYHIYEcgg85Feiazd2l/cx61pkX2ezv
#P yZVgLh2t3Bw8ZI9DyMgEqVOBnFebV2HhjXbU6He+H9QbyxJL9qsbg7QkU20K6ucZ2uFQZzhSg4AZmGVWHMtDajPkkdtp1z5kKv3FeieGtdXaiO
#P eRXiel6k9lM1vMrKQdrKwwQc9xXYWeolCHQ8fzrwsVQPo8JiLWZ7l/baCPgk/SqH27zJA4/CuEs/EGY9pPNaljq0buATg1wKlY9R17s9g0LU1k
#P WInBZe1cv4p8Oz6Pa+LtQtpZIobbSLy+tZo2KvHJ5TlcMOQytyCPQVY8MyGaeMDpXol/p9tqek3Gn3kfnWN5C8E8eSu+N1KsMjBGQTyDVYRxp1
#P 0pBi4Sq4eXJufmjRRRX158EFdF4I8RR+GPEVtd3SPLpkube+gTJMtu/DgLuUMw+8oJxvVSelc7RSaurMabTuj25rX+wdYudOM0c8cbBoZ4nDJN
#P Gwyjqw4KspBBHWukt7K38R2N1oV1FBKmoROkDXBISC52kRS5HI2sRkjqCQQQSD554c1R9c8NRPc3ck+paLIsG2Urn7GwAjCnO5hGwYHIwoeNQc
#P YA6yxuMqrBsMOmD0rxqsXRqXR9HQmsRRaZ4JRXofxb0AWWsW2uwc2uuK0z/NkrcrjzhyxJyWWTOAP3uB92vPK9iElOKkj56pB05OL6BRRRVEBR
#P RRQAUUUUAFFFFABRRRQBs+E9E/4SLxJpumEP5U8w84oyqyxD5pGBbjIQMe/ToelfU91qG/RLhmbLSSs5968g+E/hZrKxk8R3aR5ukaKyG5WIUM
#P VkfGMqcrtByDjfkYIJ7e+uilh5ZOCTXDiZpuy6HoYWm0uZ9TGvJMtgVk3Zzxmrc0oMlZt7Lg1wNanpLYxNVk2msOR8njqa0dUk3sOayDyRXVTO
#P SqbGh6UNUvhHI5jto0ae4lCk+XEgLO+ACThQelep/Eb4geDvFngKy0XwvNcB9AuNoimtynmQKAnnKem0swwGw3XKivLPE0C6D4S062k3jUtab7
#P WwDMuy1QsqgjGGDyAnrx5IJHINU/h4kN3d65pzxyvcX+lTpbbFBCyRlZ8tzwNsLjjPJHuR0qF48zOT2lpqBf0CRSXkbB6AD8cmunXFzBIB3GK4
#P fSbkKzKDx5efxJrv8ASYR9nDA8N3NY1I2ZvGV0VtD8Fz3cnmSsRGTnIr0LRvDVnaSp5g3HtmiC5htLJGDBQR2rOn19g+EOAO9cVVtqx34ZxTVz
#P 0y4tLR7FlVEB29hXjd8wTUnQdn4rr9O8QNMhV29utcVqLZ1Cc/7Vc+HTUnc7MW1KKaPR9CvkeyNoxAa3BuIzn7yHiRfwOG/Oumt/L3AHBGeK8a
#P s9Zns7iGeLa0sJ3AP91h3U+xGR+NdGPE32by5Ii/2SYb4Sx5Hqp9wePy9aWJoOSvE0wOIUVyyPU5bO0kjzIqfjXIa9pVkVLR7VYHPFZA8UvKo3
#P Sc/WqF5q5njPzg+2a5IU5rqejOpBrYyLyB2faG+UVl3toYxuByKsvduHyT3qwrfal2YBrpWiOC93oYccrI2AMirauXP3a3bTwnNfOrRRH64rsd
#P N8BKibrraR/dFTKokaQoyZ5kyM2OmRUyWTuvPH6V6Xd6FY2YPlxLkDPSuV1VSr/IoAFOnPmaCrR5U2zyv4qXVzZQaNo4YLZyRHUGCkjzJC7xjc
#P M4O0Rnbxkb355rzWvSvjVdWsuu6JbQSbprPSYY7ldpGyRpJJQORz8kiHIyOcdQa81r6WkrQSPjcRLmqSYUUUVoYhRRRQB0+kGPUNLnBmA1G0wU
#P R25mgxghRjqhAPUkq3AwhrX0zVNv7uRuelYfgS4WDxZpivb+eLl2tNm7bzMpiDdD0L7sd8Y461o32mSx3TFEIyetcmIpqW534Wq0djb3RWPfkV
#P padcyXEyeUCSTjiuVtY5TYpGT8zHAr0LwTp4Xa79V6ZrzatJQjc9ajVdSaidva+IoPCOlNf3iSusYBKoMmuu8N/GPRdbdLWSy1GyilAUXM8OYw
#P T0yR0Hua4LxtGJ9LisY4mklupFiEaLlm+gra8LavFqvii+0eO2e3spbN4UjmXHRAq8fhmvOkqcYqpy3Z6Htpqfs09D5N8a+FbrwT4r1bQLxt01
#P hMYxJgDzE6o+ATjcpVsZOM4NYNfWnxV+E2mfEDwxrvjjTL9oNW0mFi6yKBDe29up3PwN3mEDhiSCEVcDO4fJdfS4TERxFNSW/X1PlcZhZYao4y
#P WnT0Ciiiuk5Dsvhhd7PFkOmOZDb65G2mSJEisztLjyvvdAJhExIOcKevQ9jpkjwyyQTAiWFyjA9iDgivHK9c8T6oH1+21JWtvL1uzgv2FqcxJK
#P 6DzUHJxtk3rgkkEEHkVx4ulzK6PUy2tyycWbfi22l1n4farZwySFrGWLU1hjjLmTZujfp90KkrOTzgIfqPCK9/8ADuqxQSRzvEk0SZEsMihllj
#P IwysDwQQSMHrXjvi/wzL4T1uXT3mFxAVWa3uljKLPEwyrAH8VOCQGVhk4zU4KpePK+gZnR5ZqotmYVFFFdx5YUUUUAFFFFABRRRQAVf0TR7rxB
#P q9nplmu64upBGpIJC56s2ASFAySccAE0/T/DusatC0+n6Vf3cKsUMlvbvIoYAEjIB5wR+de3/C74c3PhdLrWdXjRNTbdb28KvHKsaEDdIGUthj
#P yvGCBuzndxlVqqnFs2o0ZVJJdDo7i1tdGsrfT7FdlpaRiJOACwH8RwANxOSTjkkmuUu7ppmIJ4FdDrEpUnmuQu5ME8cmvKUr6nsuCjohxYDqcC
#P sW/lwx/nVx3+TB6DnNYN5dZckULcd7Iz7t8uDnil0mOG6v0Fwjm1hVp5/KALmJFLvgEjnCnuKrSBpmPHBre8MR21lBr93ev5cMek3SK20t+8kj
#P McY4Hd3UZ7Z54rriuhyze7OF1bVJ9Z1K5v7kjzZ33bQSVQdFRckkKoAUDPAAFSaDrV14d1iz1SzYC4tZA4UlgrjoyNtIJVgSrDIyCR3rOorusr
#P WPKu73O+m0NLPxXd2ts5ls5UE9rLsKiWFwHjfB5GVIPIrqxMbSCOJc5AAqT4beHDqvg/T9dlmB+xX9xpgTaBiMoko6Dn55JDk8846AVe1zTRBJ
#P lSSBzXFWdnY76esbkN3qG23jUuM/WqC3Yd8ckGsa7muBMoMZKHvirtvDIyjCNn6VzVLJHZRuzetLjyjkE4qhqF+DesByTzmr+m6PdalIkVvEWk
#P bj0ArTm8EK91IialZyXca5eJZMt9K54NJtnZJNpJnL72Ybuc1Na6iLUSRXAZ7Gc5kA5aJuzr7jv61tReF7yd9scLYH8XanyeE54AfMZQO4zTjU
#P imONOdjLuUksZEUuJIpV3xTp9yVfUf4dqak07HIyR06V0Gl21vpqG0u1NxpU7EyRg/PC39+M9j7dD3reOhw2saSwuk9lL/AKu4QcH/AGSP4W9j
#P 6VlVaeqOmntyyONtbeSdgGXJPc12+gaBHuV5O/rVT7KkbHGMeuK3NM3AKMnFck5aHTSpxTO1sI4bWJQiqDj0qSUtNwCaz7X7o3Nx7VbFykeMHp
#P XG02z0Y2M6/wBNJGSM1zF9pAlDIRyeldfeaiGGOK5y4vP3y/WujDt8yOfFJcjPlXx6Zf8AhNvEMc0skrQ300AZ2LEKjlFXnsFUADsABXO10fxB
#P OfHvik+uqXX/AKNaucr7GOyPz2fxMKKKKZIUUUUAbXg+9ttN8W6De3snlWdtfwTTSbS21FkUscDJOADwK9O1+1Fvqd7bsuPKmdfyY14vXs15fy
#P azbadrLmRn1O3WWSSRFUvMuUlYBeADIjEYxwRwOlYV1pc6cNKzsyvp9v8AvVZvuIpY/XNdTdX/APwj1lCi2k11eKY7q5SNiot4AejEd2/QYqr4
#P ctklukklTzEjBlaP+/t5C/QkitGLUbmLxTbxQKsto1ytteAj5pzOCrufbkgDtgVwy5ZS5X0PRo3TbR1XjO4j8PaPpfiewMtxFqtsy2KMcm3lI+
#P Zie+FyB70vgq5lfwXZXjxMusalcSafbS/x+VjdK/r8oG0fWrPimG/0n4bfDm3tFEmoRanKLaNhncqkgcdxk4/Guy0GxQ+M7G0RUNtpqGwQKPl8
#P xV8y5Yf9tGC/hXkVJwhh3K21z1IrmxCRu6Hp8K6RNpptUNqUG63lQFGjI2lGU8EEZyD1zXwl488F6h4A8UX2h6hHIDC5aCZ02i5hJOyVQCRhgO
#P mTg5B5Br9C9fuv7Mulu/LHktBIJPbbhh/M15D+0H4Q/wCE+8D6XqNiu7U9KnmhTCsxkBXd5QC/xOFXbweVA43E15XDmYThWaqfDU/B9Du4gwca
#P 9CNSHxQ/I+LqKKK/QT4MK7fXZo18J+CNh/erZT7sf9fc2K4iut8Vww2X9i2VvJI8UOmW0mZCCQ0yCZxwBwGlYD2x161MuxtRbUro6LwnqO5Ahb
#P qMc11LnTdd0t/D+uo32PeZLS8jGZbGQ9WUfxIcDcnG4AdCFYeXeH7420ufQ12WoXyq8MwxscYPsa8qSlTq3ifS0lDE0LSPO/EPh698M6nJYXyr
#P vA3xyxndHMh6Ojd1OD7ggggEEDKr2OLUrfVNPk8PanO0elag6/vtgc2soPySqD09DjBKswyM5ryS/sZ9MvrqxukCXNrK0MqBg211JBGQSDyDyO
#P K9KlU51rufPYvDOhO3Qr0UUVqcoUUUUAFbHhfw5d+KtZt9OtI5DuO6aRE3eTECNzkZA4z0yMkgDkisevoH9na0aSyv1shJJe3U7eahI2IkUY8t
#P sYzndM/1wOnOebF1/YUZVF0NsPS9rUUDX1Dwlplh4b1CSA3H2izVILeOGVkhgZ2wFAz8xGSSTySSTkmui0uzj0fQ7WwR93lJyxP3mPJP5muX1i
#P KVNfTSrGK7mNoxlvn8z92z9QAOmR+taMWsxXkAkibK479ffNeRGU5UlKWtz3YxUW0ipruMEjFcZdZ3V0Wq3fm7vU1gXCDbknmrgrIU3fYzrliU
#P 2g9azW0wuST0rcgtjIQzj5RVqWNdh4wMVa3JtdHJNa+SCMDFXD9ntvBXimW5co8yW9rb/KTvlMyyEcDj5I3POOnqRUlyuTgAZ9KyPG73Gn6Vo2
#P mOsiJcq2osfMO2XLGNMr0yvlvg8/6wjjv2UVdo4cRJRiziKKKK7jzT3T4WX5X4eraKemrzzMP+2EIH9a0r1muJTnkVU8IXg/4Qrw3EW/1drNgf
#P W6mqaeVdzHPFeVXl77PUor3EisEjBwyit/SWtzkFUP1FczPJ81TWbO0qhMkscAL1NZ1E3G500JWdmdnPax7WaElFI+YIcZrktMs4ItZeRI2XaT
#P liea6FLtbKA/bJYrduyTOAx/DrXNtq8SSSPscKzcNsOPzxXNFNaM7pyu1Y7dtZEcQVeDWLd6s0pI71kvPK9sblYzJbg8yodwX2OOn41nS6hGsZ
#P ct68Vnya2RtGTZoPeM5wx4rS0nXLvRDJJHtaCUYlhkG6OQe4/qORXWeAvDGnL4QuvFuqWpvimfs9k3CsdwQFvUZPT2r0az0/T9Zh+zWeshL1U3
#P NbwpGYO2R5WOVBOOua5J4yFK99luP2cpvQ8jiurXULSXULLfHbROI54ZST5Rbph+4OD1weK2V8zTbj7NcoYpgA2D3U8hh6g1fudCj8O+N9GEVn
#P FFpviVLix1GwQfug8ag71HYchh6c1hW95PqXgnwZbNaLdXGbxBO0wikSFXAXDHqBzwa39mq0FUg9GVCbhKzN+PUdgzvGMetMk1ZM/fzmo/CPg6
#P 08TSyQnXJ1lUkGzaMRTdeu4nDD6V2N78JDZ20i6f8AZ/tGMj7YrTH8iQP0rhrV6NCSVWVvkehTc6nwo88vNdi5AkBPsayrbV1lvIUclVeRVJII
#P GM11U3w18UyoBPqnlxHOY7ONIRj6gVwXi7wJe6HIkk0s8i9jJcs/P5VvhsVhJStCd2cuNpV4wd0eK/Ee3ktviB4oSWN4y2o3Eih1IJRpCysM9i
#P pBB7gg1zFepfErRbVtCtNXUgX0NwtpM2CWmVkZkLHPVfLI6ZIYDOFAry2vrqcuaKaPiKkXGTTCiiirICiiigArvPAd01xpep2Pzk2hW+QBF2qh
#P Ijly3XJJhwOR8p6d+Dra8JalFpXiKwuLgxraljDO8iM4SKRSjtheSQrEjGeQOD0qZK6sOLs7ntfg+Q3F/bkx4idGw/YkAn+db+mWka6veXEcAV
#P ra4tWBzncyRFzx7sRXB6P4k/4RvTIdLlglk1ewvpI5Ix/dz1/nXfaNrVsfEWlSZxa3NxHvLcFSCAQ3ocV4OLVSnOTtue9hEmkdJcaoJ/ibp9vk
#P yWPgHSWuZgOQ9zjcfzkdR+Fdt8O9N1S2ktL2/sZodtjIQZWUM1xKfMkOM55OBzXnnguzazHxJ1jWZmtQNTijuZNmWCCQyEAd84WvST4pkvLG0v
#P ryG4isL5Q1vNqMaNHJnpuZeUyOleTmrlyKjTWnV/I9XAwTm5yNrxBcec3h+C4GI7u9FtMh4yGhO4Vjtp1xBF4l0CPJZmS6sXJyd8aiRP0Uitny
#P VeCJ7tXVLd1lCyNua3bGBIrfxLg1ieJPFVvo+rpfOf3tjeWCS46EPuUjPfg5rxsE5OcaVNfD/me1WivZu73Phfxp4fTwv4n1DS4pfNghZXhYtu
#P by3UOgY4HzBWAbAxkHHFYNe3ftLaTDpviyLY8hkhknswCRtEaFZEwMZz++bPPYfj4jX6Th5upSjJ7n5viIKnVlFBXSeJN5vLUuMEWFnj6fZ48V
#P zddzrjDxB4Y0vXIVjE1lFHpd5GmBsMagRPjcTh4wBk4yyvgYFaS6E03a5ytrP5TnB610Eeo+daPAx919jXKjIbNX7eTpzWNWnd3PQweIcVymyb
#P sz25Rj86/nT/iJp1pa6jpeoWkmU1rT47+SPB/dylnjkGSTnLxs/bG/AGBWZKdq7wcetXdfv1vPCXh2JoEE1rNdxeeFG50PlMqk9SFLOQO24+po
#P pKzHj3zLU5Wiiiug8oKKKKACvrz4QSxaRotrNZRCCC3sbaa4lZiQo8vzWAJ/vO7MR27YGK+YPBugHxR4o0vSdrmK4mHnGN1VlhUbpGBbjIRWPf
#P p0PSvqjVTLd6fqULKy2+oXiiXZwWVU8yT8wUWvHza04qk+u56mWQfM5mIEPjW6mllP2G0mZxauTtEk3JD47sTgZ6VxSXTG+84rsa7j810HASUE
#P pIB/wJc/jXqM+mTDw3qOqTrtCpCLRRx5YEy4I9OuPfmvJ9Qdhqpk2EK0s8gAHRWk4P44NcuElFwcVsj0qsdU0WLl8nB+tU3G7qM083CzHIIxTG
#P YY4YV0JNmTSTJomVYhntzVG+ul2HFPkuBGp+YA+5rIu54+WadAPTcKpQd9CZSUVe4mnQzarq9nYwrukuZVjAHucVxPijV113xBqF/GX+zyyYgE
#P iKrLCo2xqQvGQiqD16dT1rstPvbK3sfEV4Y2ujBp0kaqDgK02IQxOD93zN2O+Mcda82r0aEbK7PJxM+ZoK0/DmjSeItd0/S4jIpupljZ44zIY0
#P z8z7R1CrljyOAeRWZXffB+2ml8YG6idF+x2Vw7bicnzIzCoHHXdMvXHGfpWs5csWzGnHmkonpmnWn7nT9JsLREaaCMx7wAVj5CbiAByA0jHAyx
#P JrodEi0efS50mu472aNmimhMQHylsK6HtWd4Vmj1DVw10DCkthb26nOCF2mN8e4br6VmCS7OsjRbexjtpxME3KuN4yAOe4BGa+er3nNxPZtGOx
#P xesXktrq09pCkjQi4aKJ2GN+Gxj69K6nTbO9vZbqw02drezsiFvtRiGXlkPSOM9uhAA9ya73wlpen65BHo17Ot5FqYmaNmXElpdICwkUjs2K57
#P Rb220fR9L0+FsFJLh5mxxJOVAUn1IXp9a2eKShZLVGsaWnMmbPgzwIb+7VLOPyBli7yYZyB0LMe9dvL4Unh025lumS6soXaJ5FTbPbgceZxwyg
#P 8lSOlcGPF01jqzafb6nJpkcUaGMRoD5xK5yx6nJ4r1Kx19baPVTesEkltILi4jAJw7RkPx9AMj3rxq860JKo3ddj0qeG9nBSb3PJgsWjzXmqWM
#P 9pba/pj+Vd6ZJjydRiPdR3DDBxV8+D/CWoa3LZJpWqz317hzYxTCNNPDDIVnIwW5ztrn9DFprPxT0e6mUNaIlvE27gNIka8fmBXXGbVvDPiHV0
#P ksLm7W8vHvLe5h2lWJORk54IxjHvXdWrOmnGPxWuc8pu5oG61D4f6Lc6HcWUUllCqqEmHmOY2YlHIH3hk4OOldT4TvZ9UutLvWsLa0s7SKXzGi
#P TZt3gBI8d+ct+Vcze69d+LNRsrHULa2M4bbFbREtL67Sw6DIBIPpVOPxd4ke91KysrK3hsdD3faLzIeKPaedg6MxOAK8l0Z1ItKKTe7Z1052lz
#P Fv4lavLZXNjG7ql+kN1cpk42ecBGmfTCAsTWT4eFmPDplvFjNzcrb6foduwHmGNHDSTBfQtu5PWuWvJ7rX/N1m4gJuHbaFuJSfMbr5spPCoBgB
#P RgE11PgjwXbtfpq2rak+r6oGVoTZNhImP3VJ6Z9FFepVcMNhOVtaIyi5Vara6nsVv4Zt7nSlF3bwu6/MfMUttwOoxgg/StKw0rUrS2h+w6u93b
#P sAfs18CcD0Vx8y/jmpNInm8jJi2OpKsrNkjHHNWZofPkCSzsu4g7Y229K/Po5jKM/ZvVN+p9IsMlFNM5DU/iDY6XZyzXlm9hNE2xXvDvgZv+ui
#P dB9RXlXir4uatrVlHDbTaTEjfP5qXCEIQcDrz+ldb4w/4RpNHjhbR2nE0XmJtL4Ewf7rN6EAj2ry+a0lgkuo9L8G2FqEEsiXFyplZh94AMTgkA
#P 4FfX5XhsHb23JZnj4yrX+C+hyGsraa5oWs2l1dvcziJr035U7BPEpKIgyMgpvXJyBuzg4FeLV9WeFbAQaj/aGqWX/EwiRJlWQbI4Q7AKwQemfw
#P zXytNDJbyyRSxtHLGxV0cYZSOCCOxr6/B1lUTS6HyOOpckk31GUUUV2nAFFFFABRRWhoOmDWtc0zTDN5AvbmK3Mu3ds3uF3YyM4znGRQG57F4f
#P 0qOeSzkiQESabZt5aj5pisKbwD69D71CfEfmapJ5dqYmt9q7JUx5o3AHcvrg10d3E+tNe3C5+1NK88ZBwd2SawtQvtTMUwvnllVAjxAorfMMOA
#P W69BXiNxqVHc95U3Sgj2Lwtaf8JR4G8Z2UqZa8WG4UE5KlY/l+vKV6np2lWmt+G9Nhlgia1htE8uL/lnkxqAcew6V5x8LLyKz1aGORQIr61ZNo
#P 6FlPmqB65R3/KvTvC8jWqXGmStl7GVol9DH1jP/fDD8q+Oz11YNuL2d/vVj6PLVGSSZzqSjRVvPDru9w+mW/262Z+s0OMSw++Bk15f8TppZtJs
#P mgnRore/gjnYH/WQ/egc/gWX8K9K+LWkzDT5Nesrt7a70W1klj24O4MQHyO4214PcW8Ws6frk9vdPeWOlLBbIMlQUYEJJn1Vz0r1cojCrTjiI/
#P MWKk4twMX9pvWdP1XxHp/2MyPJL5120pA2OjFIlwc5J/cNnjuOvbwuvTvjgiw6/oUKLtWLR4VA/wCByH+teY19jQ/ho+FxLbqybCtLQtQj07UU
#P e4VnspR5VzGvJeJuuBkZI4YZONyqT0rNorYxNbWdKn0TVr3T7lCs9rM0Tj3BxVeM4+ldR4m0u4u9C0DX4LF4rKeyjt3YHcvmRZhJJwMFvL3Y7Z
#P xk9a5eIcEYrN6nXT3siwH3Lg81ueIVRfAfhcqoDG8v9x9eLeueXKtj8K6zxtpsmleFPDls+doubxlPqCluc/rUx0aNa8uaDOCooorY88KKKKAP
#P Qfg/pM994lnvYnkiWwtZT5gjLKzyIYwhb+EkM7D12HjuPpXWIEfTIYw5RBetGzeobYrf+Oqa8L+Dlu0ek6lI0sAS+nCIrOQymGNixIx0PnqBz1
#P B/H0rxHqEtwJ7GFypjuJmIzjsuD+RNfPZi3Os7dD3cuio07k9rqr6sbhXu/wDQ2Cu5ZsIiKxIJ9AoHHuK4GDV4dW8RXV2P3dgWCQK2OEXgfnyT
#P 7moL3WI7uNtGtGIsRhZpQcecw7Z/uisTVrC00qya5gneHHAUNxI3oB6+9VRoRinT6s2q1mlcpeMtfg1TxBctpcbQWUeI1CcbmAwW/E1zs91MB/
#P rrgfU01J441JWOTDdf3n/1qWWfzUBkO1R03SE4/SvVjTUVZHmyquTuyrNeTSfJl846kmqMgeQgc59Ca1lksVUGWWZz6AcVt6Jf2Hhu3n1u406S
#P V5IpYNMDqChuQB+9O4FSI9wO0g7iQMYJI0WnQxnZ7so6xfpoXh5fD1qYzdXhS41KaORtylc7LYjgYXIdhz820fKUOeRqS4uJru4luLiWSa4mcy
#P SSyMWZ2JySSeSSec1HWqVjlk7sK9l+ClhCmh+KtQn0+ad5xDYwyLuXKks8oQ/dLqVgb1HHTPPjVfYGkeEIdJ8P2OiQQ28H2UeVP9mkP+lXCgCW
#P QFhltz9CcYAUYAAA8/M8UsPS82dmBpc9S/Y5HStLvLrXILb7dBBfT/8AHvM6kRysezd0bIGeMZqtd6prllfXpv1EF7p7mKSULl4VJxn3U561d1
#P to4wmk62s1vfoSbS8YbJVZTyD/AHsHFXV8RwajIq68hN0kZi/tGJNxkTGNsqfxD3HIrzFUcmptbnqcsTj9H1+Lw7r6Xk2r7miZnCwqQASCOPwN
#P aPipZrSPRLYqqNqVvFewyD/nochc/UcH8KypvCOkX1/LsuEnTGBLCxCrz94g9OO1bGr6ivjPxHYLbxqLLRIFVT28tOgP1IqueCnzL5ippqm02U
#P /DfjRrC+iTULFJngUiGVowXQ44GT25qzr2ra7Fpc+qSWk5tbu4Efmt0aTkgZ6niuu0Cxsr67smubGF5mlA3MvHTNehax4abxl4Sv8ASbZo4dQs
#P rs3NocfKXUfdx6EHFeXLH0I4iKnH1O2jSnKFr7HkE3h/Um8E2OraYMX1lPLJPGB+8L5Xge4FWfDsHizUb+W6vo5ltW6KhJaVjyAvp7ntTdL8Z6
#P j4ce5sdUsmg1Ddi6trsGNJmX7sqOPuv69jWje/EtLuN0nhuniIwYYrlEUj0JUZNddeFTZRUk+vkHLbdnRabaWmhzzxxXS20l25aaaA75QD/wAs
#P oj2A7tXWZFpoQs7K2g0nRQMy3FyuSxPPC9WY+9edaP43EWFstNtLCHH+ulYDHuWbt9KZqnxERcjTm/tC+B/4+ZV/cxH1AP3z6dq8yphsRWqKMo
#P 6I6IVacYs1tSvQZrfTLTTC9oHW4Wzlx5tycjEs+OxJG1K7rRdMvNC0mzM9hFZWs1zFOYlOcGQ7SfZgQPpXz3p2r3mj6xd6ndSXNzcXqEPMBudX
#P 3BlbHoCOldlqXxd8R+JdNudMW0VY3YGO4lXYY8MrA4HXkV143BVKvLCPw9QoV1GVz3yxtnvdEfUVnGZZTBPAD80WWKbs+oOCaj8P3n9r2WpZhM
#P lyieUki9be5iyjK3oCQDXjFn4718TSTw2Gm2V3P801zGXcu3qFJwDWSNI33lzeSXVy0945knYTMPMYnJJA46158cnpQjKM/kdTxM5W1O+13x9o
#P Hh0+J/C+q3EEqzIHg2/MgaRfmUHttfmvOYfiv/Z3hqbQwn2mYSxyW0yqWVh/EM9qkutJtJPlktoyq9MrWRd2UacIgULyOK9Gnh8OlqrmdSpNu5
#P UvPGGv6vfG5kjjWON/k8wZLIedp9V74rzbx54c/cXHiZJY1NzeeVcQDI/eyKz70/2TtbI7HGODhfQ3TPAHbFZmuaWur+HNYtT5fmRQG8haR2UK
#P 0OWY8dSY/MUA8ZYdOo9jAzUZJR0R4+Po89Nt7o8Sooor2j5wKKKKACuq+HEds/jLTmuo98cKzTqNxGJEid0PHo6qffHPFcrXa/DS6aDUtUjU4N
#P zYmH65miJ/QVFR2g2aUY81SK8z2rw6gURg89657xnFdW927wwP5dvGjtKrADYSRyvfkkZ+ldboMBAPHFdLNoMWr+GdUdvlkLBY5AORjv8ATJ5r
#P 5unO1Vs+qxVNKimtzlvAV5JPptu1tIv9o2JBhyfvNGSyD/gUZZD7ivaV1i3t/wCzPE0HzaZdRxw3Lckohz5bH/dOUNfM/hqWfwb4pFvqiGGCYG
#P LzAMAEHKuPoR+Rr6E0aa10u6bTbpEOha9v8oMcrBcN9+M+ivyy+9cuaUozvdX0/A1yyfu3vqdxLFHruuWq7FfT0hdLhnIaOdHGPLI9cjNeCeLr
#P fT/AfgPXdLt7NI9U1LVRFI4P/LvuEsZHscV6pFaXWhXM1gLf/iUFFSG4gJE0ZxjJPRm+teU+KPCLQX1y2qa1NqFwrxGCIoFErPhI3GP4QuQfev
#P PyaUU3SjL3VskejjKbceZrU8v+PUEaweG5vLX7Q3nxtLtG5lVISoJ6kAsxA7bj614xXuX7RBDf2IyrtjW7vokX0CCBf6V4bX3WGVqUT4LEq1WQ
#P UUUVuYG14e15tIe6t5zLJpV/GYrq3QjD8HY+DxuRjuHQ9RkBjW14vTS5Z7HU9EVk0y9hGI32h4pE+V1YKSATgMBn7rqe9cXXVeF7c6zpGs6UDm
#P eCL+0LZWlxynEiondmQhjjnEPcDiZLqa0pWdjHYE8itb4g4/4SZiBjNlZE/U2sRNZIYsQB1PFdB8U7Y2fjOaAjBjsrEH/wDhqY7m1fWJxtFFFa
#P HIFFFX9D0mfX9a03SbZo0udQuY7WNpSQgZ2CgkgE4yecA0m7asErn1R4b8Mnw/oOm6VIk63VpAlrKGZHKTSHzJEyOMCRnAI7AcnrXJapO13f67
#P focW7XEpRs/wAIJH9BXf65qv2Q3uo4H7oXF4PXcXMUQ/Mk15vqAax8PxWQQCa62wZI53OeT/Ovl6cZSk5S3kz6JRUY2RzPhDwjrWoxpPcy29nY
#P SHKtMfnYf7KjmsTxtdx3mrfYLHzDYWIMaMesjfxMfqc/hXquoXtr4Z8IT3eyAX8EXlxbc7lZmKgE9/l5rw2N4JWZnRt5OSxbrXr0Hzyc2ttjkq
#P JKPLcikRkAAaQeoIqJ1kYgsWKjuR0q3JdWsLYWPJp1tcpMDJN+4tIiDLIBkn/ZUd2ODgficAEjpTb1OWTS0LGheFpdSeK8vpk0/QxIRNf3B2oA
#P AWKr3d8KcKoJJHArK8Sa+3iC9hkW2itLO1hFta20YB8qIEkAtgF2JZiWPUk4AGAINc1eTWtQe4YMkC/u7eAtuEEQJ2xjAA4z1wMkknkms2t4p9
#P TlnO+iCiiiqIOz+E/hlfF/xD0LSGaMLLK0xWWMSJJ5SNLsKnghtm3npuzg9K9f1PxP4n0jUGsZIILTVrK5laWcyeYN7AfdXoOma8w+Dc95o/iw
#P +Irbaq6NbzOWcHBeSNokUHGN2X3YOPlRj2xXdWdjqfiG7kFrBcX15KxdzGhZmYnJJI461wYpQlK07aHqYKLULruYGp202r3n2rVrye8uASwZz0
#P ycn9aY2pajpqFLaWSeH/nnMNxH0btXrOm/BXxVebPOitLFHA/18u5/++Vya6SH9na7cZuNRmb/AK4WeB+bEVxTxVGGjZ2fV5Sd0eA6Xba74rec
#P QXTQwxskbCZ8Dc2cDA69D+Vdto3h1fCOn3jpcG8lmPlzyEfLkA5C+uM12938Ddc8LRXV7okr3M7L81vdGJFbHQj5uorxa+udb0u+mtNXimtWDM
#P 4jzwCevSsqt8RFqk9AnD2S95HZ6PrsgvVjjZBHGgkwGwy4PJ/KvRrXxEukXnmSXDJbu29GHOcjGa8L0y4sJdXt/tDyQhvldw2Miu4n1aC60Nrd
#P WHnwuY0xzn/61eRjsEpcqUdDTA4l3ep6xa+ObHVwVvY7eXY21JJEU7u3euY+K+qeHLHwu6nR7KW7vAYrdkCq6Ej7/HPFeK6693HbXctpO6TQhG
#P UA8FTw361maXYT34E91cvPJ/tMTt/CtcLk8aMlW53ZdDsni+e9Pl+ZLp8VtCqk26sfVhmt6G9hXGAo9hTI9PC8FQVqwumwt0Xb716U53+IxjGx
#P cgvoSwJYVs2s0EmAsic1z8ekZ5Qhs9iasxaS6n7rD6Vi7G8Wzr4YQQCGBHsa0IocAGuTtLGVfuTFce9a8VtdBci4Y/WsJRVzogzQuYgQfWsK7i
#P C7j1qa6juhndKTj0rIn89gctx6U1axrcq3AABIIz6U/RvLbW9OjmijmhlnWOSKRQyujfKykHggg4INVpYyT396ueHkC+INLZ8bRcxEn/gQrroO
#P 0kcVdXiz5yooor6I+OCiiigAr1r4eaQ1poUF04cPqUzShd6lWijyiMAOQd7TA5/ujjufJa+kbLTobS9XT7co1vp0aWaSJGI1l8sYZ9ozgs25jy
#P eWPJrkxk+Wmz0MtpOpWT7HT6ZH5NsXJ+UDp6V6Ra6O8ngia0CsJp7WTp13Mp/XpXm95dRadpk9xMrmC3jeaVYwC5RFLPgEgZwD1Ir538K6pNrH
#P xU0TVJkjS4vNchuXSIEIrPOGIUEk4yeMk15uAo8ylNnq5tiOTlpI1tXvfFHiCOK1vJzI0T4xs+dSOME17h8K9TbXV/4RXxKvlSyw7Ync7TLt6b
#P T2detZCa/oK+LNReeDDwSKQ0f3XyATx3Oa1pZ4/HRNhbWdxYyW5M9pqDRlMSD7oB9/6VjiqvtP3co2S69icHB0nzJnsOl6vfabdHSNbZZL62Tc
#P kuOLuEdJV/2h/EPaqUHh20bU9NjV/Okvrl9QmkY5KwxZ8pR6KXb8ak0i6Hiexh0PxCwtPFVh+9tLuIYWcgcSRnoemGQ1pWsFx4e0q81DW3thq1
#P yfITyuECjiNVHYZ+Y14apRo1XUju90vzPoo1PaU7PZHx18e9QnuNd0u2MmbQQS3SJgfK8k8iuc9TkRJ+Xua8lr0r4zqy6xoO45P9ljn1/0ifP6
#P 5rzWvucMrUonwOK/jS9QooorYwCp7O7m0+8t7u3YJcW8iyxsVDAMpyDg8HkdDUFFAHepotpd+JtNvBut9C1Fft3mYZvJiXJmX7oLbCjrkDnbkd
#P RXOeLfEc/i3xHqGsTp5bXLjZFkHyo1AWNMgDO1FVc4BOMnk1SGqXA0o6b+7Nt5pmGUG5WIAbB64O1f++eMZOaVTFNbmk53SQUUUVRmFdH8PxN/
#P wnPhySCKSV4b+GcrGpYhUcOzYHYKpJPYAmucr074M6HHc6hqmu3E5jttJhEeFbBLTK6nIwcr5ayjqDuKdRms6rSg2zSjHmmkj0nUJpLqCzgm3E
#P 3BW6mQ9ViTIiB/3iWb8q566upNb8VWVrDM6vZZmUxqD8/8I59q2/EmtR6Los95dbDqF6wkKdNvGFjHsq4FX/Cl1pPhLSV1i/a3e4kjEjurBjM7
#P c4HsBxXhPmgnOCv0R775W1D5nCfFVtSOo22ly3kl48EayTgIqIkjD7oA6kCvPH0u6OT5LgVua9qh1rU7u9YoftUjSYZsYyf8MVg/aZYXxG5BHQ
#P KcivVpJqCujgqSUpNon03QH1K4dJJo7S0t18y4up87Ik6bjjk8kAAZJJAAJIrO1vU7e8MNrYwmLTrUt5RkUebKTjLuR3O0fKDhQMDJyzdPrCva
#P /Dm3lu4ZPP1fUxJby7Rgx28bLICc5+9cJjjnB6cZ4KuiF3qzhrOz5QooorQxCtzwh4YuvGGvW2lWu5WlyzyLGX2KBycDueAM4BZgCRnNY8EEt1
#P PHBBG8s0rBEjRSzOxOAAB1JPavXvCe74TTyXsV0tz4lu7XyDBGAY7QMwLZbnc3yryMAfN94YNY1qnJHTfodGGw8q01FLTqexaH8LfDfg7SYZ/F
#P V9Hb2MJ3Q6cJP4j1aRh99zgZwPYYAAFy++PWkaBCbLwn4fTYvCyOPKQ++0cn8TXhtzdX2t3bXuqXMlzcsc5c5A+g7U9VUAZ6V406PM+ao7n22D
#P yyNlzHd6p8cfHGokiLUVsEb+G0iCY/HrXJXvivxHqLs974h1OYnruuXx/Oq4CgDFP2KynK5qFGMdker9Spr4SlJLdTglr25kJ/vSsf61zmr6bL
#P OhfzH3j+8xJNdYbRm5Q9e3SsnVA0ULlhhl7VtSrWkkjzcdg4ypu5HpGnxzafBNKzu+1Tz25rr7SONFVFXgGuR0C487TWHQgv/PP9a6qxkGME8b
#P v6VriNz53DwUXoTTRqLu3UqpScNCwPqRkfqK7Lwb4F0PxvpX2nT7l0uo+JYkbDo3cY+tcbqcbm2yo+dCJEPoVOa4zUtf1TwP4sTV9EuHtzcBZ0
#P 2n5Wz94Ed+c1lToe2jaLszStU9laTR69rXw/13w8Gd7dr20Xo8S/vFHuvf8ACubhaOYsFcZX7yngj8K9Z+G/7ROieKoobDxHHHZX7fL5n/LNvx
#P 7V3/iH4X+G/F8a3aIm5hlbm2YBvzHWvOnXlQlyYiNvM66bVSPNFnznFCq4x1PfNaEE0sLY3ZA9a63W/gp4h0pmk0mePU4AeEYhJQP5GuFvDfaN
#P P5Gp2VzZyjos8ZXP4ng1anTqK8Hc1SaN6K7VjholOe/Q1p20lrKo3b4z9ciudsdRt5ABuBz6mtmPZIoxjH8qzlFrc2hJE91ZqQWjnRh6GsG6tn
#P Uk7Mj2rVmjUKQGP4ViXU00bkqxx70kbN3M+eM8/Lgiqb70KyL8roQwI9RVuS8kYEHH5VSkmZ+McV0UnZnNU1Vjzn4r6K1l4mk1aMvJZa7uvUkO
#P TtlY5mjJ2gZVyTgZwrJk5NcLX0BCLS/srjSdVh+0aXcEFowdrxuBhZI2/hcZPPIPIIIJB8p8aeCLnwneFoWnvdGcR+TqXkeXG7MuShwzBWBVxt
#P JyQu7GCK96hXU1yvc+WxmElRk5LY5WiirmlaVea3qFvp+n273F5O21I178ZJJPAAAJJOAACTgCuk4tzq/hhpSXeuyalMsnl6VGJ4sIxVrgsBEp
#P YEbSCTIOufKIwRnHuGi2JjC7wc4zk965/wAKeFoNCsYbNPJkljy09zEpAuJOeeedqg7V6dCcAsa7VcqqW8K7ppSERepJNeHja3tJcsT6nLMN7C
#P l7SW5xfxV8QppHhS6gR3S61NvskGx2QhAVaZsgYI27UKkjIlPUAivHfhywT4heEmYZA1a0JH/bZam+InieHxR4hMtqkYsrKP7JbyruzOiux81t
#P wBBYsTjAwCByQScDRtTl0TV9P1OBI5J7G4juESUEozIwYBgCDjI5wRXp4ej7OlydTwsZiPbV3PofXuj694K8PX97Jfy20E7XDORGgdzkn24rX8
#P SfEjwx4gistP0u6kWdplMckiFI89MbjwDjOK+Z7+xs59SbVNOmkn0m9kMlu78Mh6tHIP4XXOCPTBGQQT6V4XgstYtDYXePKdcYrwcRl1JT9pNt
#P v1PZw1dz92KPp+/0rT/FNklvEHhMYEsFynEkD9mB9Rjn1rivHehT2s1m1xq8t7KqK0rzAD+LACqOFPqa46DVPG/g+2hi0S+t9TtIVAEVwMOF7D
#P PeuB8T/GvxRJrNwutaXHHK/lARpGdoCZ5HrnJrx8Fl2KU7KacVt3PVxWJpxguZWdjz741jbq/h4EAEaVjjp/x9XFeZV6d8ahIb/wAKyyoySXGi
#P pMVZdpG65uD0/GvMa+6opxppM+KrtOpKwUUUVqZBRRRQAUUUUAFFFFABXv3w02ab8NVl1OeNdHF1NqLBCSWfCxJGwx13QlsDPG36V4DX0BDDf+
#P NND8N2SoItFsLe0jlLtj7TN5KAD6AAD8K48ZJKKTdlc7MEvfb7I5t74eJbw3d2SYwx8qI/w56t9TW3osfhe7drPWNPiVI0JW4ikdXJ/wB3JBNa
#P F38G/GDTz31othcQsdwjhm27B2GCK43VfDHiPRiZrrTZo2LZ3Ku5fzFcDlGp8EzvTcdZK5tav4D8NXUebPVFjlHbYwBHuMda0Ph58FdN1rxRFb
#P azqw/sp0JVoHCuz/wrzXms2vXcc+2dnVhxnvWvaeKpfDdvHrC3DLdsrfYYlILGQAgSsCCNitk8j5iuBwGK7U6eIjpe6MpVKWrcbHG+JvELeIb2
#P F0t0tbG0iFtZ2ynd5MIZmClsAu2WYlj1JOABgDFoor1EraI8ptt3YUUUUxHrHgrSx4X8IDxHLDGdS1iSSGwdgC0MCZWR1IJwXYlOQCAhwcOc1b
#P e1MkhllYtIxyxJ5NaOsQTafZaD4bkkDyaHbNHNjHyzyO0sicEg7C+zIODtz3qGIBegrhqT3l3PssowijBNosKAowBxUgUMDxUYOegqbB7A5rhm
#P 2fTU0CKQfarYQcVFHAxGc81OsZUYzXPJmm2oeSW6HHp7Vk63uWDbIgK4xmtsY2g1n60y/ZG3Y6cClB+8jmrJSi0c7opSJ7iJTjnIHsRXUacx8v
#P BPOa4jSJNt5ID1IrsdOk3jsOc8V3VldXPkGuSpZHRECSIO3Zs/pzXE+KNO+06K6Fd0unyZX2jPUfQGu1t/nhZT3FZtxGqzRvIAYplMUgPcHg/4
#P /hWNGfJM0qwUo2PIoF+YY4Nek+Cfi34l8DSosF481kOsMvzLXCanpz6TqstsTkIflb+8p5B/I1et4xKoDAEV114wmrTV0Xg6LkrRdmfYngv4+a
#P B4nhSK/b7JckDJXJAPvXqB+wa7ZhXFrqFow43qJFx+NfnvHpoVvMhd43HOV4rrfD3xC8UeFpkeC6kljHoxU/iOhr57EZSpNyw8rPsegpTpaVFc
#P +sdX+CvhDVmaWKxewnbndZSlB/3z0rl7n4D3lq+/TfEDbe0d1AD+orC8IftG290Ut9YhKSnguPlb8uhr27QvF2la7AHs7tJcjJUEbh9RXi1q2Y
#P YN2qK6OuMKNXY8Yvfhb4rtULRQWd7jtDLtJ/BsVxms6Jq2lk/2hpd3bEf34iV/MZFfWe5ZUYBgeOKpNnb5bdPQ9KVLO3/y8RTwafws+Lp7iMvg
#P sBjgjvVVpELDnvjA719ReKvDel6pIPtWnWknPJaEA/mOa4zxvb6Z8MPAeq+KNE0PTH1Sy8nyzdxNIvzTIh43A9GPQjnFe5hcXTrOKitXoediY+
#P yi5PofP2sG60bVlgu4Ht3MayhJBg7W6HH4Vs6fq0N5aXFncIlxZXaeXPbycrIP6EEAgjkEAggiuQ8U/G++8cSwvr/h7R3eJSouLJZIZ+h2jezu
#P MA44KnjI46huiTR6pJMdGvI5Nsywx2t0yQXUxb7uyPcQ+TxhSSDjIGRn254acFdI8qljaNX3ZHXwfDH4f3RmluE8QwO7Flis7qIxoCeFXfGWwO
#P nJJ9Sa0NM0DSvD8ctvoNlNbJMvlzXVzJ5lxcJuLBWYAKo6cIFztXOSM1jRya1ZSeVPpV/G44KtA3+Fayx62IY57mOPTLSSQRLdanKtrDuIJA3O
#P QM4BOPY1PPWkrNm0aOFpPnSNxZorGAFscY4H8hXHfEfxomgaTeaVFJ/xUV4v2eaCSAkWlrJGGJ3NgeZIrqBjdhS33W2muV8T/EJLKRrbQr1b6Z
#P 4cSamY3Ty2bBxArYKkDK72Gck7Qu0MfNrm5nvbma5uZpJ7mdzJJLKxZ3YnJYk8kknJJrow2Es+eZw47MudOlS2IqKKnsrObULy3tLdQ9xcSLFG
#P pYKCzHAGTgDk9TxXoninqnhNUn+GFpCfvDW7pvfH2e3FdHolvJA6SJkbec1R0nTBaaZZafAF8m1Xl1x+8lJy75wCcngEjO0KD0rq7NUWJYkUZH
#P BNeFi6ik3bY+kwFFxSbOi0jV5WYAtnPBzXQtp9tc3FveyQpJJE2cFQcj8a5DTbVo5RtbOTk5ruNPyUjU4+bivHnJ0pKUWfQ+xhVp2kjwf9qS+i
#P 1Dx1o00IAX+x4l2j+EiabivEK+qvjhog1vwFNcRx7rnS5hOu2DfIQPlkUHqqlWEhPT9yMjuPlWvqsFVVWimfD4+h7Cu4hRRRXWcQUUUUAFFFFA
#P BRRRQAV9B6J4wa/wDBGk6fZxQrLJHDuEbbnje3XyvmOONwAfHow69T8+V7B8JZJF8G+KZCWZLa9sdik5CGRZwxA7E7Ez67R6VyY2mp07vodeDn
#P y1Ldzc1DxL4ntWxFJC7J0MaFW/nzVVvitrkMrLcqtsjgK0ax/u2x3IPetaO1Mo8w9+9U721SRsSRgj3FebGFPZxPXanbQrHxhoesZi1XSLWUn/
#P logxn6EdK87+JFz5niKO0jiMNlY2cEVtCVAMcbIJTk4BOXldsnJ+bHQCvcvhH4T8O33juxi1axjminykaOfkEnVTjvzXzDNNLczSTTSPLNKxd5
#P HYszMTkkk9STXdhIxUny9DzcY2opPqMooorvPPCu4+GNnFHq91r1yr+ToUP2qHCNse6LBYELAjadxMgHORERgjOOHr12bTE8OeC/DelmLy77Uo
#P /7YvSSjMQ+Rbjcv8PlYcKSSGlbpkgZ1ZWj6nXgaPtayXRFC282Z3klcs7ku5bqSa0FHFVYV+UE1cjGQPSvNrPWyP0HDRskieNQFHrUyFh6VGvt
#P ViKIueciuaTPQgrbjldgOBmnnJwcEZqyqpGAMfnQZAD8qjPvXO99SZ6kOOOBWFrrEQ89K07qeeMnBH5VzOq3ksw2PyB6CrpR5po561owbMCK58
#P i8jcYAzg12WlzfMRnjNYVj4J1zWvms9PlZeCHYbVPpgnr+FehaH8JvFXkB5bWFSBnDzqDx7Zrtr1qUFaUkj5KVOpOpdImsXDKoPUiql1C09pMg
#P GZF+ZR7jmuhn8JahoqquoL9lfGf3inH5jIpkug3tqUvTElxZM4WVoJVZlB6sBnJwDnp2rz1WhLWLOr2ctmjzrxRYjUNKi1BE/e22FfHUoT/SuZ
#P tJ8hQDXp+r6Lc6LfPFPGJ9PmHyzRj5JEP8j7djXmmo6dJpupTW8YLoPnQgdV65r0aM1VhYmnN0Kl+5u2jDsRWlCiH8a5ezmYttOcVu28jkjsor
#P lqQcdz3YTVSN2aMljBcL+8jU59qksBqWiTLPpt/LCyHIG7gUyNyVHNSLuA+8axcm1yvVDdGD6HpOgfHrXtIKRaraLdxrjL55x9a9Q0T48+FtYU
#P fa5ZLGXHSZcrn6ivmkgsCCQc1RngQnGK8+tlmFqu/Lb0NoQnHZn2DdeN/CGoQebF4hsfMHYyY/SuD+IGr+GPGvgnUvDkniS3s/tnlj7QsZl2bJ
#P Uf7uRnO3HXvXzZNCqEbdw+hohjGC0jMRjjmtMPl0KMlOEnoc2IwbqxalszgvEfh258NXsVtcTW1wk0QmhntnLRyISRkZAIwysMEA8emCcivWvG
#P tp9u+FWk33n7RpWsz2iw7c7hPEr53Z42+RjGOd3UY58lr66lLmimz8/wAXR9hWlTXQKKKK0OcKKKKACvQvhfHDbJreos8f2hY47GJWjBK+cSWd
#P W/hISJl4HIkPI6Hz2uw0SMad4XTUUuN01zqPlGDZ91YYwd2c8587GMcbe+eMqybg0jbDtKomz1+YW8GmiWLAwADTdOuPNKuuOP1rjNOvdS8Uzf
#P 2XpNq0106FwhYDAAyevWrXhrWWR/LnXy7iBjHIjdQRwcivFqYeag2z6WniIOSSPYdKgVgJVILDtW+jH7H5gOHRs49K5LSNRVVWZDle49a6qKeG
#P 60+Z42GRyVzXjVE3I9+hOPKWri4EV0kgcRwXyKyyD/lnMvQ18z/EP4TzaS17q2gR+bpEGWubUyAzWLAjIwTukj53BhkhQd3Tc3tr6rHNZz2hfO
#P 399FjqCOo/HNYC+KLjSNesdYsrN7+aJQk0CqSSynCk46cfyr0MDVq0m3BX8jysywtGulzu3mfL1FdZ4+8P6f4b1O2tLKO+glaBZJra9kjkeInp
#P koFwSOdpUEDacndxydfTRlzK6PjZwcJOL6BRRRVEBRRRQAUUUUAFem/CKe7ntvF2mxy4snsIr2SPaPmkiuI0Rs4yMLPJwDg7uegx5lXafCe0+3
#P eObKDu1vdkfhayn+lZVlemzWg7VIs9XtbzyUCSDIAqS4VZ0yDzVJo8A56LWRNq6W03lykhT9015Dve6Pfhtqb+k6hLpWpWl3C2JreVZFI9VOf6
#P V4j4x0RfDnirWNKjjuY7e1uZEgF0MSNDnMbHgZ3IVbIABByODXp/2oytlG+mO9VPFekx+LrNJJFSLXrdAsd1nC3aAYEcn+0Bwr+mFb5dpTpw1V
#P QlZ9TjxdBzjePQ8foqa6tLixnaC6glgnUAmOVCrAEAg4PqCD9DUNemeOFe5/EdLSLx5q1nYLs0/TmSwto95YRxQoEVckknAXqSTXnnwsijb4ga
#P FcS3H2dNPmOoF9m7P2dGnC4yPveXtz2znBxit555dRvrm9kYmS5kaVie5Yk1z1nqj3clpNuUieJ935VdiHGKoIwU4NW0Yk9a86e9z7SirFpTgA
#P VbiY7KpRn5RViORj8oAIrA6ty2hBIGeTXR2PgrX9Q0M6zbWIlsiTtUSASOo6sq9xWFpWnvqepW9opwGyZW7JGBlifwBr2CydrTUrdwzRWKwbnU
#P H/VxLyoA7HgD6muHE1vZ28zhxWI9m+WJ5NpejXXiG8jsraLE0jbcMcY9c+gGOa9N8GadoHhbULWBtKg1RryRYJb2dNwG44/dqf4cnqeTWnZ6MN
#P OkvIvKC61rbm4vGA/49IXO4Qj0Y8bj26VtTW1vFfabD+6ijt2+1TSEcJGgzuPtnGPU1wV8U3UVKnq2cTqymry2G2Y0vw7rEyxRGe6kYyQLKP3d
#P shYqERfqDzW/q2j2txeEY82RUBRl+8GxyOvPWsKz0BtTvbnxbqXn22nxQLHaWY/1sqKWIZiejMxJxVPV9Y1q1sZLiFl0y36rFbndJn/akPJ+gr
#P yMRTdWp8eq0NYvlSaR1N1o08+mXNnLE72rEyHz02yJx94eoPTFUrXw9poRY/7PtEmWMLG8SbcNjg/Sta21m5vvC2g3dzcx28t1GqTTTdlKnJHu
#P cVYEEdxGJtO/0lUcKW3A+b68cYrzp1KtNWudcVGfQ5uTwxa/Z760+yhHmQSeUw3x5zjHH04xXl2u/CiS5aHU7SLy2hcjeTuTGeUcdQCeM17zHa
#P y2aSTMjAum1oo05HOQfw9qm+yKbVlPKTD5njHc9yK2w+bVsNK8WFTCU6i13PkTxN8K72yie/0fM8ABeS0P+thA64/vLnuPxriLW9K/I4IJ9a+1
#P 5NBt7wzQiZIbtF3YQ4DejL6fSvlHxL4du5/FGrwyWRhu1JkhEabUmC/eKj1I54r7LLcw+uxalujhlGVBpdDLt5jjg1eSTcM96yrf5WCHGfatCA
#P 5JGOK6mjrjIucuP7uP1qvIrEZ7Cp1YFcnPFMlnBQjI24rM6oNFSRVxyBmqbrtPXipp5SDkc1SE2TljxmtILU2m9LI09dtri9+FGsrBHvj0/VrW
#P 7uDuA2IY5Iw3J5+aRBgZPPoDXj1ezaeLzU/B/jPSNPtp7u6vLe3eO3t4zJI5S5jJwoyTgZP0FeeSfD/xbCpaTwtriKOpbT5QP/Qa9nDzioas/O
#P M3pNYqVkc5RXqOi/AXxVqUha9jgsbZJER3EguHIJ+YqsRYZAHRiucjnqR6N4e+A2n+EtYL66y38+1HtEvrZktQ+7I37HIbOAMN8uCcg5GM6uZY
#P Wk+VzVzGjleKq7QaXnofNFdJoPw/8S+JYkm07SJ3tnRnS5mKwwuFbadskhVWIPGAc8H0NfWtx8MrCex8+LRvDUGpRN/pFk+lwbUXsynb8wPXNX
#P 9O1rTdNeX+0ooRJP8AuJ03ZjdW48xCfuEHqK82rn8LNUY3aPRp5BPerKx8zaX8AvGeozxwy21pZNMQIWuLgMkx5yFaPeOPcjrxnmvS9H+BFpa2
#P +mabq99PaX0LlbhHiZYppWPO18kDgKoPGdoOASa9JvvEui/Du/W3s7uKZZdqPbrJ5okz/H6KRWZ4l+M66zoMdtYWDTXTsYwn3y3odorzKmaZhi
#P JJU4Wi+p6VHLMFh/flK7Oe8SfCSPwXavqOlJBdW0TbS0jslzC/dcjj8a8J12T+ztSOpafLL5E53lZX3OGP3gT35716d4v8T+NNL0SZtVsdQjsb
#P 8oMyDCswGAT6cV5nb2Nxql3ZvPEEtYwWVSc5Ge/417OAjWhB/WXc87HVKUmo0Edp4b8RNPaAq5Bxypro9N8TSWjzH5ihU5964+Ui2VTGq7emFF
#P It6Z3FvCrNI5AwvOT6D1rmq0lKbcUddGu6cFzPU6JNVEZa4LEbUJb/AA/lXnXiXxtqWm3iWujapf2M0W77XJbSyQM8pPKHDDcqAADgfMX6jBq7
#P rviaw02wjOn6hFd6kXZTDHGxjg2/xszDa/8Ashcg4yTjAbzSvTwWG5FzSWp5OY472vuQegUUUV6B5AUUUUAFFFFABRRRQAV0fw/nmt/HHh0wTS
#P Qu99DEzRsVJR3CsuR2KsQR3BIrnK3/AAMrP418NqoJY6jbAAevmrUy2ZUPiR7LdOrPIPc1yetzQrE5lUbQDgnvW40/mSyxklWDEMD2PpTI9Jsn
#P fdcOJD6HkCvIUuV6n0DjeOhy2hQT3sM81hOQkBA2S87j/StCx19bi4NnNG0d2pwYwMkn2roFhtLHzjCQvmDkKMD61n+Dvl+JOg3Vsoa4FyisAM
#P 7ue/4VvCcJt6GEuenbUofEC3sbfwNZ/wBoQJD4ikv1ayV1ZZjY7H8wkf3PNCbd3fft/jryareqanda1qd7qV9IJb29me4nkChd8jsWY4AAGSTw
#P ABVSu+nDkjynkVantJOVj03wBYPpvgnxNrrmWM6g8ejW7K67XG5Zp8r97ICQ4PA+c9ezY2GCF7VY+ytpXw08JRi58xdVubzUTHtx5RDLBtznni
#P Etnj72McZNK3z0AzXPV3bPp8p9ykki5CVzk8mryneOFIqCG3wMsauxnt/KuCaPpqTuPRQNvet/w5okes3UwmuPs1tBH5kkgXcTzgKB6n+lYiKW
#P 69BXbeDUUWGouRksxJ/3UUn+bCuLEScabcQxVZ06fum/pnhe20b/AFUrzLqkhhjZxhlhjAaU8erEL+ddnoYgOqajqN4oNhpEPnuh6Oy/cX8XI/
#P Ko7izC+JIbbpHpmj28YUf35CXY/iaitbdrjwdbIeJNd1YI3vDFlj+oNeLiKkqklbojxFKU3eRf0Islnd6zfs3mXDGZ26sMnoPcnAFa2i6OJ0nv
#P NUC+QsiyToeksi5Kx5/55xg89ix9qoXkc2qappek2W2MKouGQ9DztjB+nLV0BKX1xFpml/vtPtMRNITkTOD90HuM5Zj3OK872nsYub3Z2Rp87U
#P SnqF5NrNwsspKW/WGI8YH98+5/QVi6hbrr97Fo1spnzzMYzxGg6jPQHHr9a6XW0SEf2ZatG97KnmzXUn3LePp5jD36KO5qlY6LbxWAs9tzb6Ox
#P PmRKdtzfn1kfqqn+4O3WsMPCKtWquy6I2nJz9ymjJ1ue48RTwaNolt/aFvpz75poziCNguxI0bo20ZyR1NaGn6Nrqxvts5Y8YzGTgsPUDvWxey
#P 3N/Yf2VpDHToFUKEsFVRCP9qQjr7Dn3rjPF/gLTdK0S41Ky1PVRf2YVpJWvHYvkj39ewrabw9eSpuVr7K12FOFan7yR3lnaSm323fnLJnOW4ZC
#P O4ParxuZAqs0gYg4JH8Y/wAaytPa7fRLD7bKz3j26CZm6s2Op98YqWS3trWHC3LtIcHaE4596+Zq355QT2Z7UYpxUpLcW/jt7+ESvEs9xb7iE6
#P F17j61zGtaJa3mlmWe3ZXMSmJI+GEwPyOndSRkfhXW/avJ8sFwFYZ3kdffNUpluLHUGMcMVzayI0gjYEdOoB6jBORXoYHE1KbtE5cTRTR4VqXg
#P 3SdS1pIryc28twBNDeEbFnUcOkg6LKvOT0OKw7jwJaalFfz+EdTbV1sP9fAUKuB/eQ/xD9a7T4qeKbvw14q0W+OhRtpM6tHN5g3Bmb5Tz2YDn3
#P rqvCFpafDXwvc6nqC+TaROZlMHzGTJO3nvwa+yqY2VOhCta7lsu55lBtzlDsfNvmlVZT8pH3geDTDub/VozN6KM19Bal4S8NeLpLTxjpcAOkai
#P Sl3GVwIJc8PtHboCK6Tw74P0jRpvMt9PtUnZPuk5iuNpyRhs7W78UVczpU1qte3Zm0JyvY+brHwL4i1SPzoNMm+zHlpSuQg9wORXoGi/s/TvY/
#P 2nqd28lkFDFLTG45/3u3rXvZs7K7LX9rbmB5gMmJRGUYdSWHXHvXFQfEax0zUA91fqjCXyrhIxlJOcFsdM45xXFLNq9WNqEbFyk0ryZX8F/DLw
#P 1oF+bpEvI51j3FZ3+fZ3ZWXgjmugfSo9M1AX10lpe2Mb7opGjxNEp6HOfmHrXF/ET4qWFu8MekytNcfLsucbNuD97b247VwGr/E3xN4k0m303S
#P d91MzNH5drbkuVz1Z8Y/KlSwmPxTu5WT7nJUxWGo+9JXZ7/d3mlm1l1yG5gtZkfa8yuFUkDIDDuCK4K5+NeivpepLMs0hX5o0jj3RshHIJPvXz
#P 5L4gsXt7y01LxBa2hCB2S38y6eT5chUZAY9x4HLAA8EjBxysHju1sVtjBoUV1ImRKNSuZJo3HG0BE8vGOc5LZyOmOfUwvDMVrWk5Hn4jiGK0ge
#P v6P8XNeutTK6JYNO0qvGIvJM5VT90fhXB+Ibu7kup5PE2uW1rOpkH2RJPPmRk+9GY48iNs8AOVGc88HHD6r4117WbU2l1qUgsiixta26rBC4Vt
#P w3RxhVY55yQTwOeBWBX0NHLqNJ3itTwa+a1qmx3cnjnTIvNaLR5ru4jIWCW7udsW0Hq0KKDkrngScE9TjmjefEvxPcOv2XU5NLhjd3jh0v8A0V
#P UDEfLlMM4GABvLEevJzyVFdkaUI7I8+depP4mdJN8QvFtyuy58Taxcw5BaK5vJJY3wc4ZGJVh7EEV2uiXmna1pzXlreWFlcIQs9jd3SQ7GOfmi
#P aQjehweM7l6HPDN5NRROlGasFKtKm7o9VeKFMvc6xpNvaqQJJFvo5mUEgZCRlnbr/CD+Vc9rnjO2FlNpmgW8kVrOiia+uVAupcg70AVisaHIGB
#P liF5bDFa4uiphQjDU0q4qdTRhRRRWxzBRRRQAUUUUAFFFFABRRRQAUUUUAd7pnj+3ulSLX7eYyqm06jZ4M74DYMiMQsjE7BuyhwCTvJrqdOig1
#P GzW70/xDobxsQpjvb1LOWNtoJDJIRnGcblypIOCcV4zRWMqEHqdNPF1IK2567qdlZJdR2+qeNtCst6B/9DaW9UAkjloEZQeDwTnp6iuPvfEOl2
#P emXFppCX091dxhJL67xE0SkneiRozfeAALFuVZ1285rkqKcaUYk1MTOe4UUUVqYHpVvd3Gq+AvC4lSNYtNu7yxiKAgsmUmJbnk7pmHGOAPqbEM
#P YjQYIzUGneXa+CtAtI5/Ne4ludQkULjySzCEJ154g3Z4+9jHGTLCpYKO9clVrU+tymL9lG5aRtoxzVmJwOGNU5LgKyxRqZZzwqKMkntXtXw5/Z
#P /vNbWHU/FcktlaZ3pZKuJZB/tf3a86tVhThzTdj3vbxp7HmFhbXusXK2mmWU11O3RYULH9K9S0vQLnRLG+0u6i8rUbexDSx5yVeVyxB+gUCvYm
#P 8UeFPBFpLomhpbx33lMI7azAdi+OC7jgHvya8+0yNrzWIprkiRpNHT7SGPMkiscZPvzXj18U50paWOHEVJVGkizPfRNrus3Zc7X0q2mQ9jtUg4
#P PsTUEN9FY2/hO0lk2CCznuTuONnmcZP4Z/OupA07Udcna8023lt9LijsbSErkAAZfjuSxC/hUupaJpPj2GXTEnW3t7WTZPdWsY3Szgf6pD/cUY
#P BxXmOrBP3lokrsiNNp6HEWOuSPcSzRlhq2vM0Nq+cfZ7deGk9gFGB9a7ePUYfCunQ2liUa6khItw33Y0HBlb/ZH5selea+KPCet+CNQl1aUxaj
#P poWO3AhO0xoOFQqexOM4qaz112vBbW0q3mvXLCW6uCP3dqRwGbt8v8KetdMsLSrxjNO8RqtKF4y3Z1d9r0GgOtuEkv9buCJRbycksek0/v/cTt
#P xXUW9pe3lrHNqu6FHXmCHO9j6E9q5vS5fDnw1ilvb+68+/ly7SSHfPM57/U/kKLPxZr3iiV9Rv7S30PwrziW6mMbzemD1bnsory8XQq46X7iPu
#P x6vT7jrw9SOF+OW526+XFCAqCC3iH3Bxt9qrXdtDfwQwzxnyA6zGJv4yDkZ9vasyPUAsSSwRxW9ki8alqrCCJR/wBMoTy31aqy+KdNckWst/qs
#P uceZbWjspP1wBivIq5ViKUueOrPToYunU0exuv5lxKGGMLgc/wBKrSxvZzGSfZJAThVx19yT1NYt/wDEGz0AK2saZqtnbE4Nw9qfLX6kE4rbbU
#P rbVtIXUdJuhd27fOsluwYsB1Ueh9q51g8VRtOcPdfXc6liacmop7CTB4YLhIwrBF807xkN3GPQ0x44L+xmupZrm2YZcsGOQCRnGOo46Vn3uZbW
#P zTLOzsyP97aC2CM/Tmq2mazBJOLdQSqp5ark4+9x+pz+FbU6Uow5jKo03uWddis9csV067VLqG5h2h51wJHDDafYkZryfUPFlz4G0a90y8SHVd
#P KjvBGtlOCWgjbkZPQg9B9K9kvkjs0tdPZFawW4KyFUycBSVB7jBxg14V4+1yw1Xw34406CUSava3cDSL6wxfLuX15bmvp8kisR+7lrE8TGVPYS
#P 51uep+GfGGkan4IiSwtLfT4rkyr9jV1+VQhO4gepFeN6h8YJ3tpbO2jEYLjEpOWGOOPSuG8H6xa2OZIopvt0kbqXdvkVdp6DqfxrIgs0AV2GT1
#P IPrXrwyihSqSlLW7MPbVK6XK7He3HxS1eXTbi1Gpz+W8pcW44GSMZJ/pXILrbwBfLZ2lVt5Y8hn+lUZiqEdBTI9rdfzrthRp017kbG0cNzfGzq
#P vBFr/wAJF460WHU/9IS6ul81HHDL6Y9K8pv/ABfr+p29xa3WsXz2Vw26S0EzLAfm3ACIYQAEAgAYGBjGK9Y+Hl0lt4+8OSnoLxFP0Jx/WvDa9X
#P CxVrnzOeR5KkUtgooorrPDCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiitTw1o48Q+ItI0gz/ZxqN3
#P Da+dt3eXvcLuxkZxnOMj60AtT1TxiIG8W6nb2cRjsrJ1sraPcW2RRKEVckknAXuaxkFxdXcdjYQtPeTMESNBkkmn65fF9X1A24Lzz3UhUDknLm
#P vWPBeh2vw60uTV9UdE1d03zzMM/ZEPRV/6aN+lebXlyx7s+uhWVCkkjrPh94K0L4aWjaz4gnhbVVUNLPJ8yWuedqD+JzWZ4q+MGq+KppbTTGk0
#P /RScbgcXFwPVm/hB9BXket+NLzxtrCvMHh0q2J+zWxPAz/EfVjWvbzqsYIH0rgeGSl7Spq/yMY4hy1Ot0yNokW9t0GywkSeVRwNhbaW9zlhXWS
#P a7ZaL4hN9NLJIUiSPyohkMFYkc+hzWB4GlW3hvr67w9tIBCqHnecgkY9OK7Gy8b2Kk2uo6fb3NgxwY5IwQo9j1FeJjq/LU5UrnXRXNrc5uzurG
#P 9gmg0bXrvTr+RmZHvtsse9j1yACpyevOKuaL4pl8DiPw7rNrcWt9FhYIbbLvdxnn903dnc5Zj0HFJ8Qvhc9tFb6v4UYz2VztKxhsvGzdAPUZ4r
#P N8OasnxO8DX2h3odPFfhpWnsbgHbL5a/eQkc44I/GurDOFem+ZXj19R2lF9j2q3tE8R6JLDqUFrunX97bQtvEI7DP94cc+tfN+oeEvFPgnxJLp
#P EdxbR2Uv+kC/lPyiPONzDru7Yr0PwB4ymvLKxigtRaaWQCULrBDnoSzZLyHOaz/2mzePoXh/UbW7WWJLhoXghX5ScAqfUjqOa48DRng8a8NKzh
#P Pob4qSq0VVW6MbS9R0mz1APZ/aNc1s/wDL1dQGZwf+mMA+UfV/yr0LRvDHi/xFObzUYV0qH/n6v2E96R/sL9yL8BXkHgbxr4usIfK0vw/cwFuP
#P 9BsQC2R3ZgT+tdnb+Hfih4nm82PSbq2Z+s2o3e1QPpn+lepi4V4pwp8sfMwoSpy96bPTo9F8LaPMr3lxBc3g5+0X0pnlJHcA8D8BWfq/xc8PWL
#P tDG7XDQDomFUfQdK5ofBq8byrrxZ4vAlUY8qwZEEftuJFWrHwZ8MfDTefcTWd5KD1ubozsx/3V4r5mpg6MnevUlN+R68K6taEbHDeP/i/qfijT
#P JtD0nSi6XTCMuqFz9B2zWd4Evb7wYZ9Ek1Dyri4AluI1mMawyYOEyOp9QPpXVeOPiJqCwzad4V0a5ttLRdqz2OnlXPHOGIwo9xzXlWh22hpqdr
#P e6neanaRCTNw/lbmib0Izkkn+Kvo8JhKccJ7OMLX6bs4pVG6/M3sfQdzqEvhTRba6vpo5dSBWbyxLjYWX77jOWI447VneGpl1WSyurRQs0SL5p
#P lk5ZsliQBxtAFcr4k8ZeDvEWm3Ntplu32mJkk+1yx7JNgOCM7iXJrP0jxDp9hpMi2l3Obm+ZkFvH8gSMYBJ/vMemBXmSwMuR8yNnWbldHrJ1z+
#P 2ZBflkWWWQwiON8bowu4sR25xXmvirwJbasb/U9DvYILq+MltczBSYZkC73JB5UjaOR1rdnMXlWk2mRzottEIZ42RVYucksPX3NVfEfiCKy8Ga
#P tMiqpjs/swiUj5JJ2wBkf7CE/jVZbTnRqp0tO5jibSXvngdi09x5dqLpbiKyVgjBcKq9+2aikbHCccVp3tsvh/RrWLcUvNRBkkjI6Qg/If8AgR
#P yfpisCS544GT619HNOTLwaSjqDpzuc1G7gcJzUDF5W6k1NFGEIJHNWlbc6HJvQ3vCrNB4h0Vv4vtkX/oYrhviBbQWfjzxTb20McFtDql1HHFEo
#P VI1ErAKAOAAOABXoXgi1N/418P246SXsX6Nn+leSanqNzrGpXmo3snm3l5M880m0Lvd2LMcAADJJ4AxXpUdtD5LO3+8iirRRRWx4YUUUUAFFFF
#P ABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAV2Hw0tQ3iRtSlt/OttGtZtQkPmbPLZEIhfqCcTNFwM+4xmuPrsvh9bX
#P F4fEdtbgl59NEZx6G6gH+FTN2i2XSV5o9E+F2ihd/im+jDmNilokg+Vpf4nPsoOfqau67czeJLrbIzGwhcsob/lvJ3dv6Cta6WKGGHTbfK2NhG
#P IFCnhiOp98tk1XEcYjwo6V5Mm3NzPeXvJI5u9sESAlEAZRkVRtJZJGRY8s7EKqjkkntXQXgAVlPfiuLh1GbRdTSWFik1vKskbYzgg5B/MUo+9f
#P uNrlPpvSfg9qttoFmsupwR3m0ym2aMkIW5wWrzLxprFppfh+C5iuo21U3EltPZq3KMhxvH+ye1YXiL45eKtZ0ie1muzulGHeIbSR+FeXjUbrUo
#P obZ4kLI7N5u352zjqfbHFedgcsq80qmJtvp6HZWxVGKUKW59MfCL4iQ6z4V1jw/qd0beWOF3tJyM7CRnH4EAivLfhn4sn0b4trfSKJFuZ3hmUD
#P hlfg8VN4T0eTw1ocPiDUJJLW3uJdkRU4ZgoySB3Ga5PwvDJJq93rzuVs7EtPJJ03Ek7V+pYjiuvDYaEJ1OVaMK9ZuEE9z0XwlquhaRqF2JtHhu
#P pI7mVUluWkZcbztAVcAYFd145+LMsXhG/tobSzRZVCgw2rr5bdiCeh968w8C2FlqnluUuZL4sZHjim2l8nP3T1/Ct7xnqNt4b0cNFdXEd0Hw1n
#P dR5WUfRh2rlrQhLEx0uzaDksPK7OL8L+K9T1e4Mdzq00CEjl98g/Q16EizqWMWpaJcNjiO4eWPP64rk/C2u+GdSEf9paNHFMW+/aym2c/TOUP4
#P ivWNM8LeEdTaMx6t5JP/Lrq8OwH2Eq8GtMZN03dR0IwsItWPO77UNWt2IGn+GoWB67vMJ/Mmqo8TeKE+SC40m25+9BEF/UCvSPEXwZ1a5izo1j
#P DdWo+ZRDfxt+WR0/GvNbr4XeO7eRt3h65C57OjfqDU0qirK6sazUos6jR/iR4u0ecPc3UWoRrgmNbp04rrg/hf49aZd2ttCNN8UwRl9jEbmI9x
#P 95c/iM142/w68cxB5G0t4I1H3pZ0QD8S1P8GaReeGdZGs3tzJDeQBvJitTl5Wx2I4xRUwkeX2idpLaw41pfC9gtzK1nNpWvllbRWZIooolWc8n
#P cN56gYHB9avaG7aXpt3qLAjTFJWIuo8yeTqFVuwBOSR6ViXfiK/1mXU/t9pC9zO/mvNIhE0WTzjp1967nX9UOo+H9ESHRJEh2C1t2JAQnuEHUk
#P 929aupJ6XWprTa5bRH6B4nv4bS011kOIjsbzOFmySGx69cGud1u2l8LvcaleeVdaJrt08sWn7sN+6b5CT2UbtvvWtfaXqWraxpWjR3Ana2jS3j
#P jSMIkJz93g84PJPrmue+JWtW2ra3Fptm+7T9EiFlC3Zyp+d/+BNk/lU4aKhUcoLRg06j1OL1O+udZvZr67YNNMcnjAA7ADsAO1VxDkcZJrTgtU
#P lGCavx2cSdOcV0yqHVTpyexixWz4wRjNWBZDOTmtV9uAAB71UmmVTgYNSptnoKilqzY8HTy6PrcmrW0cb3Gk2N3fxLKCULxQOy7gCDjIHQivDq
#P 908JIZo/Fj44j8P6if8AyA1eF17GH+G58Ln3+8WQUUUVueGFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUU
#P AFdf8AC65t7bx5pAuYpJUuDJaokYBPmyxPFGeSOA7qT7A4z0rkKKTV1Yadnc97028eWwYOcSJOUcHqOB/XNWoJznnpXK+DtVfWtGubucyPf20y
#P RXEpXiVXUmNmOeX+SQE4GQFPJLGt5JcMM+teXVhy3R7WGqcyTRJeOTXIazbq7mQDDAYrqp2BFYt/FuU1zQlZnXOPMjkQGjfNWkkZI/Nt4wLlBn
#P Pr+FE8e2T8au2EYEgbHFdTl1OVRMnVNT1TVGt/7QuZXtkwqx9kHoB0FdJHcXEenabZQQRx6Y04aQDnzJR03sf0HSmazp7ND50YDxFNkqD0zww9
#P 6z9D8VTaXC9vLFHPbS/uZYpRkN6HnofetX78fcCD5KnvO57RpSWegQXNxNbWcGougcRXq/upAe6EdK8xt/FqXmoXsGv2I1PSHkIcxsd0Oehjft
#P 9Dwao61pzx6hYk38z2l3AJrVnYkKT1Qg+hBFaVpZS2UEmv6PbLLbJ+61GxZd3kMfUf3T2PauehhlSvJu7Z11K0qjUFsbh8NxWGmve6a41fw255
#P njXMlv7Sx/wkeo4961NB0LxFY2/9p+E7pLyzxultARMn0aNs/wAqPBPhPUtULax4G1ONJMYm02WTEgOOVweHU+9Oglis9YmJSbw9rsbYmt1cxR
#P Of9kj7v0PFctaouZqL1OynTSs5KxpWvxP0+3LQ694Zu9PuV+R59LneDJ90ziq1/HoniPM2jeL9WE56Wl625h7A5ANdWPGsTbLXxZpdtfRsAFnu
#P otrke0ijDcd6YPAXgjxfdJHpQmsZWPVHV0H45yK8+VeNGWsWvTVHYqUpx0dzy6/0PXIo50t5kupxlhFcQsshxz8uTtJ9q5vRtN1nV3S8aWUPG5
#P xhwuMHBwCRivSfF1inw48T6bYR6ouoxTkCeFJDJgdjjs1cr4v0DS7PxVcqLidDcyK6QKMKu4ZOc+9erSxCqRS7o8yrScJaHRWvhjWPE0k4nZZL
#P kpHGs4IJiAP8eOuc9a1dauIbLWtItpbotBo9uHlE+FiBQEhI8cnJPPrXM6HqEGmWxvp5rsW8TkQRQMFSRxxukOc8HoKoyX0mpWt/ELy2AmAlnn
#P lUnywWwoBPPU9q5lTqSqWbujoVaMY6EmoeOpLXxBpWq2UyKkcvnNbom1lPQ5P4nFccAbi4llGQHcsM+5zVbUNJ1DQ7sR30TANykg5Vx6g9DWnp
#P skcy7Qw3eldk4KnC0UdGAcajbbJUikRRjpU4Mhx2q8kOF6E0u0DPy1xOTue3CkkrozZt/QcZ61ELdiMsfwq3OpZuO1NZc8etaRZpyFtVntvBfj
#P a7tpZIWjsYYS8bFTtkuYkZcjsVLKR3BIrxqvWvFUyaf8MpFF1JHdatqqRiJdwE8EMZZ9xHBAeSE4PfBA448lr3MOvcPznOZ82Ll5BRRRWx5QUU
#P UUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAdp8OdSit73UtPnmlRb+2xCgcCNrhHV0LAkc7RIq9Tl8
#P D7xrtoZ/MAxz3B9a8dsb2fTb22vbZwlzbSLNGxUMFZTkHBBB5HQ8V6qLuC7ii1SziMOnXxYxxmQO0LA/NGxHcHkZAJUqcDNcmJh1O7CVLe6agf
#P zFwT8wqpdr+7pIp/m+tFy26M8V5bTUrnsKVtDnblMsfY1NZZyAT+dPnjweaZGQjZPFdF9LGWzNdJVCFJBlG4rC1rQhdKZrYH7Qo+7/fH+NWrq8
#P UR4HYUul3jTSBufl6UQk4aomcVN2KNhfprOjLpc7+Xf2jl7V2ON2fvRn3J5HvU3hvx3qHhjxK+obN4k/d3VvJ0lX+IGr2p+Eo9RnW6tpRDIx+c
#P Y4z6irr+CYL+EC6u2+1MMC4xx7Bh3+tbOtRkrTe5MaVeLXL0O8m0SHV4h4s+HmoiC5T5prFWAkQ91K9x/Orb/FDSPGCR6X4+0lrPWIx5aalANj
#P qf9odx7V4BbXt/4c1JhHLLBNESC0bFT+dejafJr/iWWRJtBPiKCFVaSSGPEqhhxyO9cs8Am73v2fU7FmC6o7az0zUNAimFhqgfSWO5bq3UTQAZ
#P 6yxH7v1Fcv4v8T614Wv/ACNV0LQ7oHGy4ig2iQEZBBUjtWO+jeM9EuL1dG0fWBpk6lTHPbkkKex9cetbOs6bqF/4B8PTyyRWWpRSNavJqEqW6B
#P QSYwXkIGcBsDrge1aRoSi0p6kTxkZJum7GPF4o1BYo9VtdG0iwQNkThQZP+A7iT+lM1fxbe+JiGugs9zI4ZJGjHmEjoARyfpXMX0mkWUkn9p62
#P b66TzUMOlR7lDr0BlbC7WP8AGm/gE88Zit/iTd6DexXHhayt9JMQwJZkS8nfIXO55E28EEjaq4DYOcZrp+qqTTtscE8wsmk9ze8S6Prnhy0srz
#P V7Ge0XUQWh81du7HXjt1Fc2JGdXYSsobG4A9QOldLb/EnxJ8UryHw54p1QXqXgMVg32eKPybo48s/u48ncR5eCQB5mSflrjFWaO5a0kUxzIxR0
#P PUEHn9c1To8uxnHEuZ0mheLtQ0xPss1vHqWkZw1rOu5SD6f3T7iuqtPCnhvxaPM8O6uulaoef7N1JwoY+kcvQ/jXI6HGmWUj5lPNdCllBMQXjG
#P Qevf8AOuerVSdmehhpNDNV0nxR4Rl8rWNLuIUx8sjxnYw9Qw4NU4dejc4dMV32heM/EHhyDyLO/M9keGtLxBNEw+jZx+FWpfHXgW/UjxH8P4Vn
#P P3rjS5jFk+u08VzO03pE9mjjp01qzzptQgYZU1ELgyuscKmSWQgKijkk9B+NeiiT4MXrAx2viW2Zv4PNUj88V1Wg3vg7w1ZajqnhvQzcXmm2ct
#P 6ZL6XdIVjQtheCFzjGcHrUJRUkrO50182Xs2z56+JuqKJtL8NwzSvHoUckdyjxBQt67/v9p+8QAkac8ZjOBg5PBUUV78VZWPz6rUdWbnLdhRRR
#P TMwooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAK1NE1uXRp2+TzrSXAmty2A4GcEH+Fhk4btk9QS
#P Dl0Umk1ZjTad0eoLKVtYL6GTz9OuCVjnA5DDGUcfwuMjI9wQSCCXPd7h1yPWuA0bX77Q5SbaTdbyMpmtZCTDcAZADrnnhmweozkEHmu006O28V
#P yXC+H1mivI42m/su4cM7ICciJxjzCqgMRtVuTgEKTXDWw76HoUMSnpLcju7kAZGc1WWbzMc1RkmdmIbKsDgg+tSQkjtWLpuK1OxTuWHBYEZq/p
#P ACHA7VS7Cr1idhz61lJuxrBK92dTauCKvRy/KQRWJBPsq8k2RzXHY9JNC6ppVhq6j7TCDIPuyDhh7Z9K67wB4l/wCEO1y2u1JEBCwzKvRo+B+Y
#P 61yRkUdKPNHQn3roo1JXtc4sVRg4tpanL+PviT4th8deKIrLxbrsVkmp3SwxxajMqJGJWChQGwABjAFcFq2uapr9ytzq2pXmoXKII1lu52lcKC
#P SFBYk4ySce5rsvipYbrrTNc8/e2oQ+RKjNlleBUTOMDCmMx45JyG6DFefV7cLOKaPm5pxk0woooqyArtrqV9Uh0fXwshnnY2l27ZIknjC5fJJJ
#P LI8bMTjLF+MYria9O0KJX+F9kxUEprlxz/2wt6zqO0bmtL4hNPAj1GZCACwzXU2kAkGMCuYCFdVyvQxiup00lQM968fEaM97C+8XRZt5ZAUn6V
#P lT6WBJukH4YrpoL4QJnAzWdeXX2qXceK4oyaZ6MoqxmxWkCD5kX8q6HQpUTSfF6Yxv0C/x/wB+Wrn5nDsAK2/D2nTalLeadBJHHPqVlc2UbSkh
#P A0sbIpYgE4yRnANdlCT505HHio/u2kfOFFFFe6fLhRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQA
#P UUUUAFFFFABUttcz2VzDc200kNxC4kjliYq6MDkMCOQQRkEVFRQB6Yt/b+P4XvFRIfE8Kl7q3jUKl8oHM0ajo4HLoPdlGNwTOji9eM1yWjazf+
#P HtUttT0y5e2vrZt8cqYyOMEEHgggkEHIIJBBBr057yw8YWkus6Xbx2l5GA2o6ah4hJOPOizyYiT05KEgHOVZuLEU2tVsehhq9/dkYTQMBkDI9q
#P dDKVOOhq0owcDpTntA/IrhfY9HzLMDblJzzV6KQgA5rFUPAcZrQgmWUZB+b0rOSsdEKnQ0BKOB1qJ5Np47GoiwBByKgeUF+tKG5c3dF+7sD4i0
#P e40k8y3JVrbLYAuFz5fVlHzZaPLHA8zOOBXi9epalftaaXPKjbXUqVbuGBz/AErm/ieLdvHOq3Ns8jpf+VfsZCCfMniSZxwBwHkYD2A69a9fDN
#P 8tmfP4yCjPQ5Giiiuk4wr1Dw/cQp8Kk2yo08Gtys8QYbkV4ItrEdQCUcA99p9K8vrr/Bs5utL8RaKPLElzAt7B8jF3lt9zbQRwB5bzMc/3Bg9j
#P FRXiaUnaSNWPUklvYmB+Vk2n6109rc5Qc/jXmFtctHKpGcZya7bTbsyLgGvKxdM9vCT6HSNdAhRk1BLMCwxVaMb+WzTpFORiuFI9Pm0NCzjErM
#P 5GVTpj1rotGZrW5guE+/E4cfgc1h2a+XbhR1PWt3SF6kelWpkuPMeAeMtB/wCEY8UappQDiG3mJgMjqzNCw3RMSvGSjKT069B0rDr1T426Iltf
#P 6RrMflgajC0EoDMXaWHaNxB4A8t4gMf3Tkdz5XXv0p88FI+Ur0/Z1HDsFFFFaGQUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQ
#P AUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAVb03UrrR76G+spmhuoTlHAB7YIIPBBBIIOQQSCCDVSigD1GxvbXxDay39jGkM8YBu7Jcnyf8AbT1i
#P JP1UnB6qzTRy9u1eZadqN1pN7De2UzQ3MJyrjB6jBBB4IIJBB4IJByDXrXjO3srW5TUdAWZdOvUinW0nwJIBIodM4JGCGHrj1rza+GSfu9T1cL
#P inJWkUZoww5PHrVF2MbcZA9RUqW+oLbvMfLl8ttskcbZdffHf61CJo5R1wRwQeoNYSpNI67pu6HCdgeckVIMvnAquuM+3rVTU9UWFGggYFyOXB
#P 4UUoU3KVkaSmopspa3emZlgU5ijbn/aNavxNkub+28MXDQP5Wn6XFp0svVRKryuB7ZRwRnrhsdDjL0GxOpaigcHyY/nb0613V3pS61CdOePzZr
#P 9Wt4FyikXGN0OGfhcuoUnj5XYZGc13xkoSUTy6sXNNs8XooorrPPCun+HAkk+IHhiCOV4/tOowW7lGILJI4R1OOzKxUjuCR3rmK6r4ZHHxJ8HH
#P 01iz/wDRyUpbMcd0R6jY/wBn61fWZH+oneMfgxFdBo/3BiqHi0/8VfrDj7rXkvP/AAM1a0aTZJsINefidY3PXwztM6mNTtp6DMwHoKSM/IKmhi
#P JbdXlt2PYWyNqCPdEvFbGnR7aoWMZaMYratImDIPUispSsjohC5Q8faK/iH4b61bxea02nsupRRq6qpMYIkLbuoETyNgYJKjGeh+X6+1fDty2m
#P 60NpIKlZFzXyZ4+0iPQPG3iHTYLSS0tLa+mW3hk3ZWHeTHy3JBQqQTnIIOTmvYy6rzRcWeBnFDkqKa6nO0UUV6R4wUUUUAFFFFABRRRQAUUUUA
#P FFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFd14W8RtqIj0i/Elxduq21lKcsT0CwsOpHQKR904H3cbeF
#P oqZwU1ZlQm4O6PToblneQKsqzxj5ygIO0eo7EVLeS217AHmeQyoCVlUDd7A+o/Wq+n6pFregLfun2jWLQmO+zKRLJHkbJjgDIOdjH5jlQWOXFR
#P ytpz2n+jpPFcbh+7LB42B756g150ocrPWp1FJJo0J9EvdK8NNqj28c4fAZG/gUjAauEtIJLmYALuOea9o0e9M9hFBNES0ilUEi/u5xjlM9jXLS
#P aXa6dczR26bUYh1z12nt+HT8Kxo4nli4yWp0SoOck09Cpp8QskwmS7YLHpml8Qam9qtkYGxcRTLcAg/d29D+dWdkaZZjgDkk9q4/ULo6hduy52
#P thFH+z0/WtcO3OXMzPExUY2iVfFuippmofabOJ10i+/e2rEHavALRZJJJjLbeTkja2AGFc/Xq1xqV7aXdno0FnBqNrfW8aSWNxGJFaVVZCy91f
#P GQHUhhng159rujvpVzlYp1tJSfKaYDORjchI43KTg9OxwARXoxlfQ8idO2q2Mqul+Hb+X8QPCj/3dVtT/wCRlrmq1/Csxt/FGiSg4Md7A2fpID
#P VS2ZnHdHTavCL/AFK+nUfM07yD/vo0ulP/AKRtYc1Z0lTKzO4zu9adLALe/jkXgMcGvMqO+jPZpR1udLbjIGe1a1ra7xn1rOtUDIuO9dFYxny1
#P rzqisevT1Ra0uImVIscZrfijAniyOd1UtOh2yh8ck1eZitxGO4NccndnfTVi5qObXUIZM4yBXgnx50q8t/HD6tMubTVoIpIJFB2/u41jZSSMbg
#P UBIBOA6nvXvmuHiInqB1ryj47Q3V54a8NXqpm0tLieCSTcPleRUZRjOeRE/PTjnqK9HK52qW7nlZ3TUqPN2PCqKKK+gPlAooooAKKKKACiiigA
#P ooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKALNhf3OmXkV3aSmK4iOVYAH2IIPBBBIIPBBIP
#P FegWtra63pkWsWUQgVZfIubZXyIZcZBHJYI/O3d3Vhk7cnzar2k6tc6NdefbMPmUxyRtykqHqrDuOB7ggEYIBGVWnzrTc1pVXTfkenQeYJI0Qy
#P qYmDbd+VJU5B9jTJ49VubhpksjJGATsikV3AyT0B96q6Tf6ZrNrI2lvfR6tBFJcy2l28ZjeNWA2xuCGdwp3EbRwrHtmo9MuJLyYxmJEl6hi204
#P +tec4OL95Hq063MvdZh6zq88jPbtG0IBwytwam8N2/m3kU7L+7iYMR/eI6Vu6l/phS31NGcE4SU/6xD/vfxL9ajkmh0qDylXBXgADkmtHOPJam
#P Cg5O8yj4kvJLXWLW7gk2yW6Bww7MXJrpL2GL4j32pqtrFBc6hbfbLXcQPLuFQMQCSoAk2MpycDcCRlRXAeIEu0uVF0mx5FVwmQcA9M12vhHUrX
#P TVsbudw/CQsiD5lUqytj3GRW0lywT6o51FSk49DzXWND1Hw/etZ6nZy2twMkLIOHAJXcp6MuVOGUkHHBpND/5DWm/9fMf/AKEK+hrcwPCdP1G2
#P i1DTn+9b3C5UnBXcvdGwxAZcEZ4Nbmk/s8eC5tGk13T9S1xrqyjadYZZ4SBIg3ANiIEjI7EURxUWrS3MZ4SUXdao8h0ZP9HU46gGrF/AN0bAHh
#P hSaUm2BfpirtyhZMY7g1yT+I9Sloi7Y4CDArqdOwUGa5iy4UehroNPJZMdq4qp6NCR0diN0u7+BBx9aWeYJfxBvXNGnEjHHygVn6hNt1CBgfvE
#P jHsK4bXZ6OyNvXWxbI+a81+LVyZPhzDH2Gqwn/yDNXa6xc+db47YwK87+JZMngBmzkJq0C/j5M/+Fd+XxtUR5mba0GeJ0UUV9GfIBRRRQAUUUU
#P AFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFAG34R1weHPEunak5f7PFJtuBG
#P iszQOCkqgNxkozAdOvUda7XULQafIDKlybQIJLO+giJE0bDfHuDAdQR1wRXl9ereHY9U8ReGE1G0mnkm0wC1uIbaQGRURR5UvlgD5duEzyT5ZO
#P ck1hWSVpM68LLXlE02+k1fT/sslrLJIzbkbZ9wj73zHjBpifYdMuhf3UyXN6wLJzmK3PY5P3iPTpXNvqGox3BhN1K4WQnYzMeT1+Wt/R/Bupah
#P GLy4CWlinD3t/wDJGg9VXqx+grBU4xd0d0k2rEGheHLvxZrccfyyXdy+Vjc4yOpdz2GOc1sjSbbw3rJgt76C/gUFTIi8K4POM9R70X+v2WjWFx
#P pPhlZpftAC3erSjbLOP7qj+Ffbqax438qIbjhsct61nUbew4wUY+Z6Al0ksauW5r1X4V3z3N3Pp7EGK8hZGX8MZrwDR7xp4Wjzyp617F8E/On8
#P Sl1BMdvCzMfTPAFc7VtTS91qeRGL7BdXdoeDbzSRHPqGIp5k3YBNbXxM0w6F8RtcgwRHcyC6j44IcAn8jmuXWbJ45xWklpccWb1sdiKAa39Mfq
#P PWuevLa70eGJr2HYknCyKwZWOAcZHf2ret9K1m100ancWEkVlHIkbO5wQX+7leuD61xVEduHudTGxt7VcY3MDWFM++6Vz1XIFaDyhrTexxgdKx
#P RIfMXP51xRielzaFjUrvy7XnHA/WvOfick8XhHw1N5sgt9Qu7yQxhjscxiJVYjoSN7gHtuPqa7HWpSYCi5Z3YKoHc5wBXj3j64lfxVf2kiyIum
#P N9gWN5C4TyvlbHoGcM+B0Lnr1PsZfT9654eb1fc5e5zVFFFewfOhRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUA
#P FFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABXX/DPULy28aaNZ2tzJCmpXcNpLsYg7XcLuGOjDcSD/ADBIPIV0/wAN+PiJ4R/7C1p/6OSomk
#P 4u5UG1JNHe6h4i12y1W6t1uY2ngmePzvITfwxH3se1VJ473W5PtGqXc1xJ2Mj5xVzXox/wk2qYH3rqU/8Aj5qRVO3AwFrym3Y9+DVjO+zRxNsU
#P DAqNrNZDgnAq7JGFcZPNBjJQ460vMirpsVtOtJbS5aNMuZcBAvJPoBWT4j8falpdwmneHdXuLOG2JM13p11JH9qkYLkEqQCqY2r1/iIJDDHTC8
#P j0Lw/rGsXBkE8EX2WyKMyN9plDBWDAHBRVeTnH3MZBIrxeuyhTTk5M8/EVnZQR6bY6zrHi3wvNqGpT3N9caJcRwPezy75DFOHKKxIydrxvySf9
#P YBwFFO09TcOz5/cxYZvpnp+NWPg5rlgmneKPC1zAZrzxGttHaxs6xo7oz/LuJ4c7xtHcgjOSAdG30F7C4FrJ5nlXTfK3G793nepx3B9Kzr+62k
#P jSg5Sgnc7bQbOxk8M6/HcCQwJqdq9oGGCsjFsg/VRg/SvVPHGjS3tv4jtYkVTqEtjJDK/yqAFHftjBryW2s500rUAXEsMjrcvHvwS8HzEA9MlG
#P Nep6L47OveH3n+zobiIRrLbuQA6ZAXbnnhM5PrXz+O9rGUZw2Z9DglG1pHlD3Ej26wlgdpKsR7cVUaUqB+Vat/pFhpVxPLf6m1tYTys1msUJll
#P ljycNjgAdsnk9qwmkQqGRiYucMwwSPpXXGGibKlPcsvcrpUMutTeWY9Jhe8AlRmjeUfLCjBecNK0ankdeo6189XV1Pe3M1zczST3M7mSWWVizy
#P MTksxPJJJySa97+I1hNbfCB9UjmkRLvWLexcIxAkjEMshVgOo3qhwe6g9hXz/Xr4CKUG/M+bzKo5VFF9AooorvPOCiiigAooooAKKKKACiiigA
#P ooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACuj+H0gi8e+FpGOFTVLVifpKtc5XoHwdiC+K
#P 59QM/ltp1lNKqbc+aXAg25zx/rt2efu475EVHywbLprmmkdVeMJtVu5z83mSu2fqxpw6VWiJALHoTU4YjGD1FeVJWPap9itcjA3ehpkEhYEcnN
#P WLqL5DxnI7VBaJ82CMChblVVoYnxF1FE0nR9KiadXZ5bydc4icHCRnGeWXZL1HAfg8mvO67f4k28q3Wk3BikFu9s0aSlTtZllcsoPQkB1JHbcP
#P UVxFelQ/ho8bEO9RlrTdQudI1G01Czk8q8s5knhk2htjqQynBBBwQODxXvOtqyfabBHMV7p1/Isb553CQjP4g18+V7Jdb9RbR7pL7z01OyhuHu
#P 7jeS0yptm3FuSRLG4J7nnnOawxa2ZvhJbxfkeleHNJ0OWyurO/1pnyoaVVOV4yN2OxA4z6V0B0WTS7i2t4buOfSZGaOTYimYL5e8IZBztbpXii
#P z6lLeWE1nK/mR7T5SR7kYjBI46+4r1bwlbA6VqGo3MwQlhui8rDJiRcP7Z3YHtXz+JpTp3nzXv0PosJOMly2Oc+J11ImoxTiMPh5LcqOANm3aA
#P Ow2kflXC3Oqyqq+UE6ZIY/d9q7z4rQeQI2YMzSahcsQD6beK8xTaWfbYud4wqsScH1r0MLyunG5zYrnjNpbF3xn4q1Gb4YadotyitaXWsPdQup
#P wI2hhCsuMc7vtAOc8behzx5RXWeOrkR3dpo6S3B/stHjuIXyI47ou3mbQe4AjQnAyY+4AJ5OvXw8eWCPBxU+aq2FFFFbHOFFFFABRRRQAUUUUA
#P FFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFeu/DdYLTwXcyJLILnUNS2SoSNgSCI
#P FCBjOSZ3zz2HTnPkVe8WtrPpnh7wnp1xJG5i0z7SvlkkBZ3adeoHO2RQfcHr1rlxUrRUe7OjDRvJvsUEjHkRnsSc0YVevHHFTxAG2Ps5x9MVBd
#P KVjXg9M1xS3PWjoiVvmjFRQxbGPHBqa0UvbxsTnK08J8pxUbIqWqOc+Jsm7wv4YXGAt3fcemVt68wr034mqV8PeHPQ3V5/6Db15lXpYR3pL5/m
#P ePi/4r+X5BXqfgi4k1HwcyyJM40W/WJX80tiO6RsRqpHygPC7deTKeByT5ZXtPwssJbPwbftdQ/6PrWoWzwAhlYpbeZvcZGCpaXaCCeUccYqcZ
#P JRpXfkPCJupb1O08FILaz1K0mvZfssGnXEh4x5M44yvvwBmvYtd063hQQmFktvMikWWLA2qIFIyP4gWGOe5rw6yu4rC2kywIeBxcKWyu1jvIPq
#P cha9etdZn17wqsOqRkiY/ZyyEZkWTGwqB0KnH5V8rj5SvF9L6n1uXcsrxZxnia6t9W1L5dsq28bM5OCBLI25hn2AA/OuS061/tPxFpmnovFxdR
#P RkAdi4rZvNMl8Ly3emXAAmib73ZweQw9jXN2zzA6lcWs8kNzaafe3Mc0TlXjdLd2VlI5BBAII6V2UneK5NiMS0lr0PGvGmsW3iHxj4h1izSVLT
#P UdQuLqFJQA6pJIzKGAJAOCM4J+tYdFFfTpWVkfGt3d2FFFFMQUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRR
#P RQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAV7lczl20Hqc6VZRfTFnGa8Nr2m1uobu30G8VZEgl0uJU8xQCXhUQP0J43Rtj2I6dK5MUvhZ2YTV
#P tFiFlfT3cdFdvw+UVPLAJ7ZWzjC1lMzQ+Hrh16yPIw/Ftoq1qNw9hpzSYyETOPwrkcGelEdp0X+hxDPQfnyaldtuccEVBp0rnSbd8ctGD+dXIt
#P Pe4e3jaaOFJT80srBUjUcszMeAAMkk+lZz93cpanGfFDVI3sfD2kKsbS2yz3kkiyBiDMyqEZf4SFhVuTyJBwOp85rY8U6smueIdQvoTJ9lkk22
#P 4kRUdYVG2MMF4yEVQeuSOp61j16tCHs6aieJXnz1HIK98u40sfCHh+K0UwwtZW6gbiQC8QllIJOfmeRjjoM8cV4HX0/LBay+C/BV1HNFJai3t1
#P kdCGx/o6K447q0bKR2ORXHmO0PU6cEruXocYukz3GiapcbZFSOJpMMcZUMOcfSvoj4XeEBpVkL03MGoafIgkikcYaDK5PFeSW2pGe0niu0EK6g
#P RFIcZ8uJzt491HNekfDXxEqaILW8uPLWWPyVULw+SU/A4AP418xmrqVcNyR011Pp8qjGnNtmZ8fLfZZadqELFJkkELOP44yCQPzGa8j8MT5tPF
#P dxd3CxQQ6FfjdKwUb3iMaLz3ZmAA7kgd69R+IX2m7+HegrI3+licIGc9Qm9c/kBXhPi28u9D8LSWYx/wATuYRyyAg5jh2PswR3d42yCMeXjkE1
#P 35NTkqMaTd9fwRyZtPlnKfkeZUUUV9SfKhRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFF
#P FFABRRRQAUUUUAFFFFABRRRQAV3Xw/1VGjvNHnaAM4M9luT941xlFMat/tIDw3dFAwThuFoqKkFOPKy6c3CSkj2WZSNKhibkh4wVIwR8/StvT7
#P SHXNU06yuxizlmXzvdF5I/IVy2i67F4pijja8ij1ERxiWO7mw87ptG5WIw7OcHbndndwcZO7Aty19ZQWZP2m4cxrgdNwxn9a8yV4u0j2YTUo3i
#P TTRJK7eSojhdiY41HCrngVPqep2+maJrMs0byRppdxCAgBIeVfJU8kcBpBn2z16V0N74cTStTGnpL5wW0LSMf4Wz19q86+IOtQaTot5paLuu9W
#P 2Y3IcJbrJu3BsjkyRgDrwrZx8pqKac6iQ6r9nTcmeRUUUV7J4QV9XRaEdA8O6F4fe0mkGikLcyj94k8hk3uqkAHBZ225GcYzXzr4Q8L/APCQ3M
#P 01w0iaZZlTctDgytuztRBzy20/MRgYJOeAfXrrxT4uTxJN4s0q3jVJCR9jYeYFAGPmQjk9815mPXtbU4ytbf8AQ9PAR5bzaPRbbRvFVlq0154f
#P 0O3uYQSVS+i52E9RngYHeujTw34s1HfPd+H9OtZ3ZGUW8/B/Cvnu3+I/jCwv/te27Ry2Wj2uEIzkjHoa6TXPj74z1S5hms4m0uKEY8q2jIDHHU
#P 5r5/E5fi52jDlt31Pew+JpRu2z1H4meGtbvBaSR21rb6NplqRie42/vB95sDuegr5o+Iuope6HoMSxeW0Fzd5OfvZEBr0/VfFXxR8d2EM7WN1b
#P 6TFDi4Ma7FnA6sc9TXlvirTLjUfDovreCUQ6bO7XHmIwISTy1Vs4wfmXBGc/MOCM49XLKMqKjGq02ux52ZTdWLcUzz6iiivePnwooooAKKKKAC
#P iiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACvQNC+Lus6PbLBJ
#P a2N0wdSbt4tt0FGBgSKcZ4+8ysck5z0rz+ionTjPSSuXCpKDvF2PYL34uaabAyQwald6hPhpobrYkIbaerqS0ihscYTIzyteUahqF1qt7NeXkz
#P TXMxyzt+QAA4AAAAA4AAA4qtRU06MKfwourXnV+JhRRRWpid78PPiB/wAIoGs7m61S1s3lMyz6ayeZCSuG+RsB922McsNu0kZzg+xat418S2eg
#P aFr3hnxbrUtnqySsI76ONZV8uQxnIUsOqnv0xXzBX0F4blE3w68HQHkRwXOR9bqWuHFxULTXV6noYStN/u+iJIfjR8VVzjWZXXsJIUP/ALLWnb
#P /HT4nIAZlsLpB/z1sozn9K0NNsbd4yWjU/hVyW0t0Q5hXGK82deDduU9mnhG1zcxTX9oTx3NtR9M0sHsTa8D8K1PFXjvxfq/wZ8V6vea1HCFRb
#P R7CC0WNJEmZYmy3X7rn8aw7dYDIf3ajB44pfHHmX/wANvENhZKHk8lJ3QMB8sciux59FUn8OKzpqCqR5Ypaq/wB46sJKlLW7Sf5Hy7RRRX0h8q
#P FFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUU
#P UAFFFFABRRRQAV7x4bjm0/wl4ftrlNkgtjKF3A/JJI8inj1VlP4814PX0RcW0dtcCzt2d7azRbaJnILFI1CAnAAzgDtXHjHoonbgl7zZuWE5ML
#P bfSpjO7YBJ96y7JzbMM9GOK2iiuAQa8KorSufVYfWBmTgx3HyenNZNxqDfYPEEBPD6VeD/AMhNXRR2wmuwD1YYH1rA8Q6LJp9nqlznKPp14p9v
#P 3LVrRkrpGFdNRZ860UUV9IfHhRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQA
#P UUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAdd8NtMXUPFENw8myLTF+3HDYZijKEA4OfnZMjjjPOcV67Zx+bIz/nmuT+HWhJZ+HV1D5XutSd
#P iCMEpCjFdvTIJYMSMkEKncV3FonlIRgbu9eVi6l5O3Q9nAUtEWLmIPAuByDnitKyVnTGDxVa1UOjZwa3NJ8qVWXp715U2fQUkVIxsnjk2/cIPS
#P tG0uBLq9khXH73j86stZIATuFVbWPOpWzgfdkBH51MddWXWhZHxtRRRX1h8GFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFF
#P FFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABVrTbGTVNRtLGJkWW6lSFGckKCxABOO3NVa6XwFpUuq
#P eJ7Ixnalmwu5G4OFQgjjI6ttXjpnPapnLli2VCPNJR7nt9jaWmm262dquLa1QRJkAEgdzgAZJySe5JNTWStN5jntUWoxfYbWMn70p3GrFpHJHp
#P r3oPygdMV4E5XVz6ejT5dEXdNjLwyHo2eKLF3jNwMkccY9a1bBIJNBM5IRz6nrTbO0R7eVyecgVyOWrPSiti9pQmexYOS0meM+laul2ZEqSMvy
#P xgsfyqTw5GszS5X5Vwv6Vc+IVotn8PPFcwGFOmzp+JjYVjB3qKHc3q2VJzZ8H0UUV9kfnoUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFF
#P FABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFewfB/Rf9BvL54/nuX2IWjwQickq3cFjg
#P gd0/Lx+vp3wTYGysrO3aNIHtraOKRFxgSBfn6cE7iST3NcWOqclO3c78up89ZN9BdXtGuoeDhhgKvua0r0R6Z4XlQn5go4rlb3VJNV8ZPZ2bE2
#P 1rh5COmR/wDrp+r6lNfa1Y6InzNOw3r6Lnk15Dpy0XzPoE4q7+R1F1A9l4QsDJ954fMYHtzxWhph26Dbzt/Em81y/jbxA8mp2WkQLmOULFx6A0
#P a54judJtrHR4oh59ztiGR90Ecms3Sb+ZsqqVz0XwjfRG0LkgeZLuya4v8Aac8Xm28LaZ4egdg+oTedPgAgxx4IUnqDuKnj0P48Uvxo0XTbYW9r
#P bX07QA7TsVElYdOS2Qp+mfbtXkHiTxJqPivV59T1ObzbmXgAcLGo6Ko7Af8A1zkkmuzB4CSre0mrWPPzDNISoexpu7Zk0UUV7h80FFFFABRRRQ
#P AUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFAHZf
#P C/RjrHi62JVXSyQ3TKSQSVwFxjqQ7KcdOD9D9A2lj/Z+n30pJ8yKKSQhhyCB6V49+z/4y0fwP8QotQ1slbOa2kthLtysTsVKs3oPl69sjtkj6M
#P 8VHTL2z1XUrXUrW9uNZjjjt1t3DAR8EsSPUV4uYykqiVtD6HKYw9k5X1PJfCmnfYZZX5e4vGV3b0J5AqxpFhJceMLzUuuIzHGP7o3Bc11HhnR4
#P zbxXUhKCSeVEY/8ATOIkD8wKXwjZQre+ZcDbDNIsGc4wSCwOPTIrnlJ3k0dkILlV+5yNxZzL43s7sHe8W5RCRxgcZ/WnfEOWG5W/muAke20uCG
#P Y4/wCWRVRk9yzAD3xUXjfxJ/wh7nUokilvZV8u2SQZXcWBdmAIOAo6juV9a8m8U/ELVvFsSRXa29vEPvJaqyiTkEBsscgEZx6/QY6qFGpUcZdE
#P cmKxNKipU92zlKKKK9g+dCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooo
#P oAKKKKACiiigAooooAKKKKACiiigAooooAKKKKAL1nrWpadF5VnqN3bRbi+yGZkG4jBOAeuBipZfEWsTxPFLq1+8bqVZGuHIYEYIIzyMVmUVPK
#P t7Fc8krXCiiiqJCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKAP/2Q==
#M iVBORw0KGgoAAAANSUhEUgAAAaQAAAMZCAYAAABPh0C3AAAgAElEQVR4AezBiXcV9J0o8M/v3mwQCMhWotaloGKtK+201K1CxbavC1Y6PZ3Ke+
#M N57V81c449Yztt57UzTl1aUXGvK3WnLqgoIgiEJSRku/d+H6f0jFuUoCEk934/nxIRUkoppZOtRISUUkrpZCsRIaWUUjrZSkRIKaWUTrYSEVJK
#M KaWTrUSElFJK6WQrESGllFI62UpESOkEKI4KKaU0ASUipDSJKqiiioIGamggpJTSxygRIaVJUkEXFmABOnAYe3AQYwgppTSOEhFSmgQFHViKC/
#M ElzMNePIMt6MMYQkopfUiJCCl9RgVtWICL8E18FQuwB3/GJryE/RhFGF9IKbWkEhFS+gwKqpiPL2I1rsEKdOMQXsRDeByvYD/GfFCgjhrqCCml
#M llIiQkqfQRU9OA/X4Ju4AAtQxRj2YSuexjN4ByMI76mhH7txAKMIKaWWUSJCSp9SQRfOxDX4Di7DIrSjIFDDIezENuzDGMJ7RrADT2MLdmME4Z
#M OFlFJTKBEhpU+pivm4DNdjDT6PLhTvCTQwgsMYRcN7AmPYhafwAJ7DXowhjK+BOupoSCnNaCUipHScCgo60Is1WI8vYz6qxhdoIHxUA4PYhsfx
#M ON7CMMIHBQJD2I/9GEJdSmnGKhEhpQkqqKITXZiNL+A6/C+cgy4Uxy/QwAC24zW8ixGEj6rjAF7B89iOQTQQUkozTokIKU1AQRvm4TScjkU4G1
#M /DxViENp9NHcMYwBDqxtdAP17CA3gC2zGEOupoOCocv+LjhZTSpCsRIaVjKKhiPlZgFS7GEixELxagA8Vn10AD4agwvlG8i7/gIWxBHw6hH8MY
#M Qw0NBMInq6CKNlRQvCfQQA11hPGFlNJxKxEhpWOooAfn4Rqsxgr0oAPtqKKYWg0M4128gtexB7uxA/txAPswgDHUUEf4qIJOzMcSdKPiPQ0MYh
#M 8GUEN4T6CGUdQRUkoTViJCSp+goB2fxzX4HlZiMdodVZw8DYziEPoxgP3Yg314F29hLw6gDwOo+6gq5mI5LkQv2r2nhv14C3sw6qhw1Cj24i3s
#M R01KacJKREjpE1QwFxfgB/g2lmEWiukh0EAddYxiGMPoxz4cxG68iT7UED6ogrlYjgvRi3YUR9VxGH0YQM17GjiE53APXsIwwntCSuljlYiQ0s
#M eooAun4wp8F1/FErSZngKBQAN11DCGAfRhAA0fVdCOU7AY3ah6T6CBGuoI72lgPx7Bf2AzBhGOqmMMNYSU0keUiJDSOCroQi++jGvxdZyBWaiY
#M OQKBBmqoI4yvgiraUEHxUeGjGujHs9iIv2IIgToO4h30YRQhpfQBJSKk9CEVzEIvVmINVuFMzEbVzBWOrTh+gVG8izfQhzEERrEND+NZ7EPdB4
#M WUWlyJCCm9TwVdOA0rsQZfw5mYjar0cRoYwzDGEAiM4HX8EXdjG0YdFWhgDHWElFpUiQgp/V1BJ07FP2ANvoYz0I2qdCyB8J5ADbvxODbhdYwg
#M UEc/dmE/aggptaASEVL6uzYsxlfwHVyOM9CNqvRpNTCMHdiKvRhDYASv4WH8FYNoSKkFlYiQ0hEFXTgXP8B3cS7moCp9VnWM4DBGEAgM4i/4LR
#M 7BfjSk1IJKREjpiILZuBT/hG/hNHRIkyXQQDgqMIDH8Avchz40pNSCSkRI6YiCbqzEjbgOvWiTTpTAITyGm7EJfWggpNRiSkRI6YiCbqzEBqxF
#M L9qkEyUwgCfwb7gffaijjjoaUmoRJSKkdERBN1ZiA9aiF23SiRI4jOfxBzyBAxhFP/pwGA0ptYASEVI6oqAbK7EBa9GLNulEGsUOPIc3MYiDeB
#M VPYwdGpdQCSkRI6YiCbqzEBqxFL9qkE6mBIRzAIEawB4/gNryIIYSUmlyJCCkdUdCNldiAtehFm3SiNVBHAzXswt34dzyNQYSUmlyJCCkdUdCN
#M ldiAtehFmzRVAjXswl34JTZjECGlJlciQkpHFHRjJTZgLXrRJk2lGnZiI27BZgwipNTkSkRI6YiCbqzEBqxFL9qkqVTDLtyDX+MvGEAddTSk1K
#M RKREjpiIJurMQGrEUv2qSpVMdePIo7sQUHcQD7MYSGlJpQiQgpHVHQjS9jA9ZiKdqkqdTAAN7AC9iBPXgJz2EnxqTUhEpESOmICnrwVfwUa7AE
#M bdJUCtQwiIM4hB14AHfiFQwjpNRkSkRI6Yg2fA7fwI+xCqegKk21QAN1jGI77sT/w/MYQkipyZSIkNIRnTgb38UN+BK6UaSTJTCGt3AHfoPnMI
#M SQUpMpESG1vIJOrMAPsQ7noBNFOplGsR1/xG/wHAYQUmoyJSKkllfQhRVYj3VYhk7pZBvDTmzCf2Iz+jCKkFITKREhtbyCLqzAeqzDMnRKJ1sd
#M +/E87sefsQV7MYaQUpMoESG1vIIurMB6rMMydEonW2AEfXgVj2ITnsU+1KXUJEpESC2voAsrsB7rsAyd0nQQGMNBbMEduBOvYVhKTaJEhNTyCr
#M qwAuuxDsvQKU0XgVFsxx/xazyHwwgpNYESEVLLK+jCCqzHOixDpzSd1PAO7sIv8RcMIqTUBEpESC2voAsrsB7rsAyd0nRSw05sxC3YjEGElJpA
#M iQip5RV0YQXWYx2WoVOaTmrYiY24BZsxiJBSEygRIbW8gi6chxuwDsvRiSJNFzXsxEbcgs0YREipCZSIkNIRnViG72EdLkA3KtJ0UcO7uBu/xJ
#M M4hJBSEygRIaUj2rEUX8f38HWcig4UaTqoow8P4zd4EHtRl1ITKBEhpSMqmI2zcRW+g5VYiDZpOmhgAM/j97gD2zAqpSZQIkJKf1fFXJyP7+J7
#M OAedKNLJFhjBK7gV/4mXMYKQ0gxXIkJKf1fQjtPxbfwEl2A2ijQdjGAr/hu/w0sYRkhphisRIaX3aUMvrsONWIluFGk6GMFruBW/w0sYRkhphi
#M sRIaX3acNSrMWN+DLmoEjTwQhew634HV7CMEJKM1yJCCm9TxVLcDV+glU4BW3SdDCC13ArfoeXMIyQ0gxXIkJK71PBPFyM72I1voA5qKBIJ9MI
#M tuJW/B4vYRghpRmuRISU3qegA734MtZgFc7AbFRRQUWaaoEhvIxbcStewQhCSjNciQgpfUgFXViKy3A1LsFidKMHs1FFkaZKHX14CrfiXryNUS
#M k1gRIRUhpHBZ34HC7AF9GLpTgPZ6MHVWkqBEawFXfgdryIftSl1ARKREjpY1TQgXlYiPk4A1fiGzgbXSjSiRYYxJP4N9yLXaghpNQESkRI6RMU
#M VNGGDizBlbgeX8VCVKUTLdCPh/GveAAH0ZBSkygRIaUJKCiYi4twA76Ns9AhnWiBfjyIf8GD6EdIqUmUiJDSBBV04lysww9xHjpRpBMp0I8H8S
#M 94EP0IKTWJEhFSOg6dWI4fYD1WoAtFOpECB/EA/hUPoR8hpSZRIkJKx6ETy7AO67ECXSjSiRKoYw/uwy/wGAYQUmoSJSKkdBw6sQzrsB4r0IUi
#M nQiBMfRjK+7Gf2MLhhFSahIlIqR0HDqxDOuwHivQhSJNtsAY+vAynsCDeBq7UZNSEykRIaXj0IllWIf1WIEuFGmyNTCAF3EXHsYr2IMRhJSaSI
#M kIKR2HTizDOqzHCnShSJOtgX14BL/Cn7EXowgpNZkSEVI6Dp1YhnVYjxXoQpEmWwN92IRf4FEcQkNKTahEhJSOQyeW4wdYjxXoQpEmWx192ISb
#M 8SgGEFJqQiUipDRBBV04B+vwQ5yHThRpstXRh024GY9iACGlJlQiQkoTVMF8XIJ1uA5noUM6EWrYg3vxCzyBAYSUmlCJCClNUCfOwlp8D5fiFF
#M SlyRJooIERbMdd+C2ewxBCSk2oRISUJqCgG5fhp7gWp6IDRZoMgREMYhAH8CLuxgN4G6NSalIlIqQ0AQVzcQV+hqsxHxVpsoxhL17BNryDv+IZ
#M bMMgGlJqUiUipDQBBT24Cj/HVehBkSZDYBgv4y48jrexG/twGHUpNbESEVKagArm4Wr8DFdiLoo0GQKH8TR+jXuwE8OooyGlJlciQkrHUNCOpf
#M gmbsRX0I0iTYbAIDbjl7gLu1BDSKkFlIiQ0jFUMQ8X4rv4NpahS5osgUFsxi3YiJ2oSalFlIiQ0jF04PO4FutwGRagKh2vQAOB8EGD+At+hY3Y
#M hZqUWkSJCCl9goJOnIvrsQ7nYhaKdDwaGMVhDKGOcFTgMF7Af+JB7EFNSi2iRISUPkFBF1bgBqzDcnRKx6OBIbyLN7ATQ2g4KjCKN/E4tuAgGl
#M JqESUipPQJCjpxHn6I63EOOlGkiWhgGDuwGY9hKwbQQDiqgQHsxn6MIqTUIkpESOkYOnA2voMbcBG6UZGOpYFhvIMncS+exDsYRvigOmqoI6TU
#M QkpESOkYqliMK/BjXIlFqEqfpIEhvIOncA8ex1s4jIbxhZRaUIkIKR1DQTcuwj/iOzgTHdLHCYzgHTyBe/AY3sJh1KWUPqBEhJQmoANn4bv4Mb
#M 6EWSjSeBo4iKfxB9yHN3AYdSmljygRIaUJqGIh1uAmfA1zUKTx1LAH9+PXeBT7UZdSGleJCClNQME8XI2f4Ur0oEjjqWEXNuKXeAoDCCmlcZWI
#M kNIEFMzFFfgZrsZ8VKTx1LATG3ELNmMQIaU0rhIRUpqAgm6sxAasRS/apPHUsBMbcQs2YxAhpTSuEhFSmqAuLMf1uAHnoRNF+rAadmIjbsFmDC
#M KklMZVIkJKE9SO0/Bt/BSXYDaK9GE17MRG3ILNGERIKY2rRISUJqgNvbgON2IlulGkD6thF+7GLXgKAwgppXGViJDSBLWhF2uxASvRjSJ9WB17
#M cD9+jT9jP+pSSuMqESGlCWpDL9ZiA1aiG0X6sAYO4mn8HvfgLYwgpJQ+okSElCaoDb1Yiw1YiW4U6cMCI9iGe3E7nkYfalJKH1EiQkoT1IZerM
#M UGrEQ3ijSeOvqxBX/CXXgJg2hIKX1AiQgpTVAberEWG7AS3SjSeAI17MUT+C88iHcwipBS+h8lIqQ0QW3oxVpswEp0o0gfJzCMbbgXd+Bp9KEm
#M pfQ/SkRIaYLa0IvrcCNWohtF+iR19GML/oS78DIG0JBS+psSEVKaoHacim/hp7gMs1GkTxKoYTeewB14BNsxhEBIqcWViJDSBBR0Yhm+j/U4H1
#M 0o0rEEhvAWHsO9eAo7MYQaAiGlFlUiQkoTUME8fBn/iGtxKtqliarjMN7GU/gztmAH9uIwaggptaASEVI6hoIOfB5r8SNcirmoSMejgSG8i634
#M K17AC9iGAxhFIKTUQkpESOkYqpiPy3A9rsUZaEeRjlcDYxjAHmzFU3gSr2I3DqOOQEipBZSIkNInKOjEmbgW1+MSzEdF+rQCDYzhAN7Ac9iM57
#M EDAxjCGBoIKTWxEhFS+gRVzMdKrMManIFOFOmzCtQwiHfxCp7Fq9iBd7Ab/aghpNSkSkRI6WMUdOIsXIt1uATzUJUmSyAwgoPYhZ14E1vwNF7G
#M ftSk1KRKREjpY1QwH5fhBnwTn0cHijTZAnWMYQj78Cruw5/wKkYQUmpCJSKk9DE68HmsxXpcinmoSCdSIDCKnbgHv8JmDCKk1IRKREhpHAWzcB
#M F+jO/gTHSgSFOhjr24F7/AYxhASKkJlYiQ0jgK5uAf8M9YgyWoSlOljj5sws14FAMIKTWhEhFSGkfBHKzCTViNhahKU6WOPmzCzXgUAwgpNaES
#M EVIaR8EcrMJNWI2FqEpTpY4+bMLNeBQDCCk1oRIRUhpHwRyswk1YjYWoSlOljj5sws14FAMIKTWhEhFSGkfBHKzCTViNhahKU6WBPmzCzXgUhx
#M BSakIlIqQ0joI5WIWbsBoLUZWmSgP78BD+DQ/hABpOjJDSSVQiQkrjKJiDVbgJq7EQVWmqNHAIf8H/w33YiZrJ10AddTQQUppiJSKkNI6COViF
#M m7AaC1GVpkpgBNvwIB7G2xgzeQKBURzEfgxiDIFAIKR0gpWIkNI4CuZgFW7CaixEVZpKdfRjG17DftRMrgYG8Q624k0cxBjGMIJR1NFwVEhpkp
#M WIkNI4CuZgFW7CaixEVZpKgRqGMIhRhMnVwAj68Dpexm4MoR/vYh/6MYQx1FFHQ0qTpESElMZRMAercBNWYyGq0lQLBBoIJ0YDIziIPTiEEezD
#M NmzHO9iLfuzHfgyhLqVJUCJCSuMomItVuAmrsRAVqRkFAg2MoY46DmMf9mAn9mAPtuJFbMcA6ggpfQYlIqQ0jioW4Ar8b1yBBahIzS68p44aRj
#M CIQRzAq3gET2E7DmEUNQRCSsepRISU3qegDXNwJlZjHS7GHFSkVhMINNDAKPbgRTyOLXgbfejDIGoIKR2HEhFS+rsK2rEAX8AluAr/gF50oEit
#M roEx7MObeB1v4nVswRs4gFE0EFKagBIRUkuroIIKOrEIF2AVLsF5WIpZqEjpqEANQ+jHPryFZ7AZL2MXBlBHQ0rHUCJCakkFFXShB3MwH+fgcn
#M wFZ6AHnahI6aMaaGAUh/A2tuBJPI03cQDDqCGk9DFKREgtp6Adc3AaluN0LMFyXIDPYw6qKFL6ZIE6htGHl7AZL2Ar3sZ+jCCkNI4SEVLLKKig
#M E4uwDBfjUpyF+TgFp2AWqlI6Pg2M4SDexmt4EU/hBezGCBpS+pASEVJTK46qoANz8DlcgK/iYpyNBehAG6qoSOnTCdQxjIPYjidxP57BLgwjEF
#M L6uxIRUtMpKKigDW2YjUU4E+djJS7EqZiDdhQUKU2OQA2D2IZHcR+exbsYxhgCIbW8EhHSjFdQUEEVbWjHHCzAPCzEF7AC5+IsLEIXKihSmnyB
#M BgawDU/gMWzFTuzBAOoIqaWViJBmlOKoggoqaEMHZmMeFmEeFuMMLMECnIZTsQDdaENFSideHYPYgVfxOl7Cs9iKg6ghpJZVIkKa9goKqqiign
#M bMRjfmYAGW4gychUWYj0WYi1mYjS60o6BIaerUMYJD2IfX8Agewss4iBpCakklIqRpq6CKdsxCD+ZiFrqxBIuxEL04DUuxGN3oQDvaUFBBQZHS
#M yRGoYwz78SLuwwN4BQdRQ0gtp0SENG0UR1VQQTt6sBS9OB1L0YM5WIJFmIce9GAW2lFFcVSR0vQSGMNePI/78BBewUHUEFJLKREhnXQVVFFFO2
#M ZhFnpwNi7COTgVCzELnZiNWWhHG6ooKFKa/gKj2IsXcD8ewss4gDpCahklIqSTpqCKbszHXMzDYizCYizHF3Ea5qATVVRQQUFBkdLMExhFH17E
#M fbgPL6MfdalllIiQplRBQRs6MBdn4DycjkVYiiWYh4VYgNmooqBIqXkExtCHZ3An7sU2DCOkllAiQpoSBRW0YzZOwVKcjvNxEU5HD+aiG+1oQx
#M sKipSaU2AUO/AgbsOT2I1RhNT0SkRIJ1wF7ZiDxTgd5+B8nInT0Yu5aEcVFRQUKbWGBgbxKu7HPXgOezGKkJpaiQjphCmoYjYW4yx8EefjXJyJ
#M UzALHaiiSKl11dCPV/AA7sWz2Iea1NRKREgnREEVc3E2Lsal+CLOxELMRjsKipRSoI4D2II/4k68imGE1LRKREiTrqCKHizH13EFzsdSdKMdBU
#M VK6f0CY9iF+/FbPI4DqEtNq0SENKkKqpiL5bgSq3EhFqETFRQppY/TwCE8g1uxCW9gEA2pKZWIkCZNQRVzsQxXYA0uwWJ0oEgpHUtgFDvxGDbi
#M z9iOIYTUdEpESJOioIoeLMMV+AYuwRJ0okgpTVQDQ9iOh3EbnsBe1KSmUyJC+swKqpiL5bgK1+BCLEEnipTS8WrgEP6KP+A2bMWw1HRKREifSU
#M EVc7EMV2INLsZidKBIKX1aY9iFu/FLPIUBhNRUSkRIn1pBFT1YhstxDS7FEnSgSCl9Fg304yHcjIewH3WpqZSIkD6Vgip6sByX4xpcjCXoRJFS
#M +qwCh/Es/gN3400MoSE1jRIR0nErqGIuluNKrMZFWIxOFCmlyTKKd/Aw/oTHsQPDCKkplIiQjktBFXOxDFdgDS7BYnSgSClNpgaGsA0P4g48hT
#M 7UpKZQIkKasIIqerAcl+MbuARL0IkipXQi1HEIW3Ab7sSrGEZIM16JCGlCCqqYi3NwJa7BhViCThQppRNpDLtwL36NJ9CPhjTjlYiQjqmgirlY
#M jiuwBhdjMTpQpJROtAb68Qh+gQfQh4Y045WIkD5RQRU9WIbLsRqXYAk6UKSUpkLgEB7DzdiEPtSlGa9EhPSxCqrowXJcgW/gYixBJ4qU0lQJDO
#M BR3IxN6ENdmvFKREjjKqhiLpbjSqzGRViMThQppakUGMDj+AXuxR7UpRmvRIQ0rjbMxXJcjjW4BIvRgSKlNNUCh/Es/h134m2MSTNeiQjpI6qY
#M i3NwBa7BxViCThQppZNlBK/jv/E7bMEwQprRSkRIH1DQhbOxBmtxMRajE0VK6WSq4V3cg1vwJA4hpBmtRIT0PwrasBir8ENcjqXoQJFSOtka2I
#M 8/49/xIPZgTJrRSkRIf1PQhlNwAdbiWzgHs1GklKaDwCBewh34E17CIdSlGatEhPQ3FczFefgmrsWXcAqqUkrTyRj24kncjvuxHSMIaUYqESH9
#M TRs+h6txA76KxWhHkVKaTgLD2IaN+C88i340pBmpRIT0Nx04E9/BP+IidKNIKU1HdezDI/g1HsQe1KUZqUSEpKAb52Mdvo/l6ESRUpqOAgN4Cr
#M /CRuxETZqRSkRI2rAIV+BHuBKL0SalNF0FhvA8foM78CZGpRmpRISkE8vxfVyPL2I2ipTSdDaCN3Abfo8XMYiQZpwSEVpcwWxcip/iWzgN7VJK
#M 010dfXgUv8WD2I0xacYpEaHFFczBV/HP+CYWoSqlNN0FhvEq7sBt2IJDaEgzSokILa5gDlbhJqzGQlSllGaCGvrwBP6AB7EdwwhpxigRocUVzM
#M Uq3ITVWIiKlNJMEBjGm7gPf8Bm7ENdmjFKRGhxFczHFfg/uAoLUJFSminqOIjN+A/cgx0Yk2aMEhFaXDt68U38BF9GDypSSjNFYAh/xX/idmzF
#M EEKaEUpEaGEFs3Ae1uH7OBezUKSUZpJRvI37cDuewm6MIaRpr0SEFlbFKfgKfoTVOBXtUkozTQOH8DLuxyY8jz6MIqRprUSEFlXQiTNwLX6ISz
#M EPFSmlmaiGg3gZD+F+vIA9GEVI01aJCC2qgh5cjB/iOpyJThQppZkoUMNBvIqHcS+exV7UpGmrRIQWVcViXIWf4HIsQFVKaSYL1HEQL+Nu3IGX
#M MIiGNC2ViNCi2rAU1+JGfAVzUKSUZrpAHX14Av+FB/AORhDStFMiQotqQy+uw41YiW4UKaVmEBjBW9iE27AZfahJ006JCC2qHafiW7gRl2I2ip
#M RSs2igH8/hVvwRb2BEmnZKRGhRnViG7+NHOB9dKFJKzSIwgtdwG36Pv+IwQppWSkRoQQWzcSn+Cd/GaWiXUmo2Y9iBe/E7PIX9qEvTSokILahg
#M Lr6O/4trcAoqUkrNpoEDeAa34h5swzBCmjZKRGhBBT24Ej/H1ehBkVJqNoFRvI0HcDsexx6MSdNGiQgtqKAHV+HnuAo9KFJKzaiBAbyCu3A7Xs
#M QgGtK0UCJCCyrowVX4Oa5CD4qUUrOqYS8ex+9wP3ahJk0LJSK0oIIeXIWf4yr0oEgpNavAYbyMW3ErXsWwNC2UiNCCCnpwFX6Oq9CDIqXUzEax
#M Dbfjt3gBQwjppCsRoQUV9Pj/7MH3l9T1/Sjg5z2zhV1glqIoUiyxxYKCPeoYCzZEUSAaE7/55tzL32VOisGGBVZsYEQjqKCwsTdgMSwgCMLW2Z
#M l53R9y7snhrCYWYKd8nociVqCIApJMJtPIStiF57AS2zCIkBl3KSI0oYQCiliBIgpIMplMIxtFH9bhMbyNQ6jIjLsUEZpQQgFFrEARBSSZTKaR
#M VXAQ7+BZrMNODCNkxlWKCE0ooYAiVqCIApJMJtPIAsP4Eq9gFTbjECoy4ypFhCaUUEARK1BEAUkmk2l0FXyDN/EI1mMfyjLjKkWEJpRQQBErUE
#M QBSSaTaXSBfmzBn/Ai9qAsM65SRGhCCQUUsQJFFJBkMplGFxjAO/gzXsBulGXGVYoITSihgCJWoIgCkkwm0+gCQ+jBX9GNXSjJjKsUEZpQQgFF
#M rEARBSSZTKYZjOBzPItV+ACDCJlxkyJCE0oooIgVKKKAJJPJNIMK9uN1PIrX8BUqMuMmRYQmlFBAEStQRAFJJpNpBoEhfIhVeAafYURm3KSI0I
#M QSCihiBYooIMlkMs2ihF14Dn9FDwYRMuMiRYQmlFBAEStQRAFJJpNpFmX04QX8GVswgJAZFykiNKGEAopYgSIKSDKZzP8X/rukfpWxFy/jL3gL
#M hxGOrYSEHJKxAoGqfwlNKkWEJpRQQBErUEQBSSbT3AJVlDGKKsLREhJa0YockvpTwdd4A49iA/ai7KdLyCGPPNrRgXbk/FugjGEMYxQVVBAITS
#M RFhCaUUEARK1BEAUkm09wqOII+7MMgqo6WMAEzcBoKaFF/AgP4CKuxBp9gAOHHScihDZMwBZMwBaegC61ICAQGsR/7cQSHcRiDKCMQmkCKCE0o
#M oYAiVqCIApJMpnkFhvA5Xse7OICKo+UxFfNwHc5FJ3Lqzyj24FU8gY04gIofJoc82jERJ+EMnIUZmIbTMBWtSP6lgkHsw14cQB++wC4cwjBGUU
#M FoYCkiNKGEAopYgSIKSDKZ5lXBQWzE49iIg6g4Wh5TcQXuwbU4Ba3qTxWHsRmP4iXsxqjvJyGPCTgJszALZ+I8nIVp6MRkdCDn3wKjGEA/+rEX
#M n+FD7MRu7MFhlBAIDShFhCaUUEARK1BEAUkm05wCo9iFtXgMWzGAcLQcOnEeFmExzsNEJPUlMIhtWInnsAsl/10OrejCbFyIBfgZTsUMTEE7cs
#M gjZ6xAFRWUMYiv0Ycv8QG24jPsxwDKqGowKSI0oYQCiliBIgpIMpnmVMVhbMOTeB47UfLtWjED1+NXuBbTkVdfAqZUChAAACAASURBVEPowUp0
#M oxcl3y4hoRXtmI5zMR8LcCFmoBOtyCMh+X4CVZQxgsPYgW3owcfYgf0YRkUDSRGhCSUUUMQKFFFAksk0n0AJ/8R6PIHNOISKb5cwCZfgV7gDc9
#M GmvgSG8D4ex2psR8m3y2MSTsZpOBMLcCnOwHS0I4fkpwmU0Y892IEPsAXbsAuDqGgQKSI0oYQCiliBIgpIMpnmU8YhbMNqvIjtGEH4bu04HYuw
#M DPMwEUl9GcEXWINn8BGGEI6Ww0ScgQW4CGfiDMzERLQgh0AgEP67hISE5N8CVZTQjz704G94E70YQEUDSBGhCSUUUMQKFFFAksk0lwqO4GO8gh
#M fwDxxCxX+Wx1RcjfvxS5yKFvWlgv14C2vxPvpR9W8JeZyE+fgFzsM0dKINOSQERjGEYZQRvltCHhPQiVYkRwtUMYQ92Ix12IReDKCizqWI0IRy
#M mIIb8H9xHSYjyWSaywi242WsxVbsxyjCf5YwAWfjbtyLn6MDSf0IDGMXetCLYYSjtWAazsXZmI5W5JD8S2AEX2En+jCAqu+WQydm4QxMRxtyxq
#M piGLvxNtZjE3ZiEBV1LEWEJtSCmbgND2EBJiLJZJpHYACb8Re8jD6UEL6fFpyCG3E/rsZU5NWXKgZxEAOoGCuHCejCJLQi+bfACPZiGzbiYxxG
#M xXfLYwouwNW4ADMwATljVTGE3diCddiEnRhERZ1KEaHJJHTg51iKu3E22mUyzaWKQ3gVD+N1fIOq7y+HAuZjKRZiLtqR1JcqKqj6bjnkkEPyb1
#M WUsA9bsQ5vYBeGUPXdcpiEM3E5rsWlOA0dyBmrimH0YQtewib0YgAVdShFhCaTw1RcjQdwI05Bi0ymeQRG8SVewCN4F4MI319CO07HQizBfHQh
#M rzlUMYK92IZX8Do+Rz8q/rOEFkzGbFyGm3A5ZqETOWNVMYLdeBvrsAm9GEBFnUkRocm0YjYWYjkuQxdyMpnmUcVhbMMqPI8dKPnh8piC+ViChT
#M gdbUgaW2AEe/AuXsEb+BxHUPH9JOTRgdm4EjfjCsxGJ3LGqmIY/8RmrMcm7MQgKupIighNZgLOxj24Fz9HB5JMpjkESvgS67EKm3EQFT9cQhvm
#M YiGWYj66kNO4AiXswztYh7/jC/Sj7IfLoRNzcCVuxpWYjQ7kjFXFEPqwBS9jE3ZiEBV1IkWEJpIwAedjKe7B2WhHksk0hzIOYivW4GVsxzDCj5
#M PDFCzAUizEbLQhaUxlHMC7eBEb8Dn6Ufbj5dCJObgSN+NKzEIncsaqYhh9eBsv4w30YghVdSBFhCaS0IELsQyLcRbaZTLNITCET/A81uI9fIOK
#M Hy+hDXOwEEuxAF3IaTxVDOAjrMUL+AiHUfbT5dCJ2bgSt+AKzEYncsaqYhhf4g08h03Yi1GEGpciQhPJoQuXYTkWYjZaZTLNoYKD2IiV2IC9KC
#M P8NDl0YQGWYiHmoA1J4wiUsQev4ym8gX0oIxwbOXRgDq7CTbgSs9GJnLGqGMAneAlr8R6+QUWNSxGhibTgFNyI+3E1piIvk2kOo9iFtXgUW9GP
#M 8NMltON0LMQSzEcX8hpHFYfxAZ7D8/gYg6g6tnLoxBxciZtxJWajAzljlXEQ27AGL+ILjKhxKSI0kVbMwZ24H5diIpJMpvEFhvA+HsNqbEfJsZ
#M PHFMzHEtyC09GOpP4FRrAD69CNd3AAZcdHHh2YjSuxEFdhFjqQHC0wij6sxyN4G4cRaliKCE0ioQ1n4i78CheiA0km0/gCA3gLf8RL2IuKYyeh
#M HXOxEEuwAF3Iq38VfI1NeAIb0IcSwvGTQwfm4lrcgStxClqNFTiMzfgLXsYejKphKSI0iYROXIClWIyfoV0m0xwC/diIP2AdDqDi2MqjC/NxHx
#M ZiLtqQ1K/AEL5AN57C+xhE1fGXwySci9uwCBdiEnLGGsbnWIOn8T4GUFWjUkRoEjl04Rr8BjdiBvIymeYQOIyNeBiv4ACqjq2ENszBQizDAhSQ
#M U58Co9iHN/E0NqAPo06cFpyEq3EfipiJNmNVsB8b8SQ2YA9GEWpQighNIo+TcRP+B1ejgCSTaQ4VfI3X8Ee8joOoOvZyKOAyLMNCzEYbkvpTxT
#M d4D914CZ9iAFUnTkIHzsGduBsXYiJyjhYYxGd4Ht14H9+gogaliNAk2jAXi/AA5qEDSSbT+AIl9OIFPI6tOIJw7CW0YS5uxb2Yjy7k1Z8y9uAV
#M PI438TXKTrwWTMfVWIYbcCpajVXG13gXz+NVfI5+VNWYFBGaQEIHLsYDuAtz0SaTaQ5VfIN38RRexE6UEI6PPLqwAPfiFsxFO5L6MopdeA6PYi
#M sGEE68hAk4G3dhCS7ARCRHC5SwF1uwFq+iFyMINSRFhCaQMAlX4ne4BTOQl8k0h1Hsxjo8gbdxEBXHT0I7TsdCLMGlmIK8+lLCLnTjr+jBEML4
#M yOMkXINlKOJUtBorMIIv8Teswts4iIoakiJCE0iYjGvwe9yI6cjLZBpfYARfYDWexAcYRDi+8piC+ViChZiLdiT1o4RedGMlejCEMD4SOnAO7s
#M DduBCTkDNWFUewDauwFjtRQqgRKSI0gRym4nr8D67HNORkMo2vigG8h1XoxhcYcfwltGEuFmIp5qMLOfWjhF50YyV6MIQwflpwEq7BfShiJlqN
#M FShhO9biSfSgH6FGpIjQBFoxC7fiASzAZORkMo2vjH14HU/gdXyFshMjhylYgKW4BXPQhqQ+lNCLbqxED4YQxk9CJ87BnViMCzAJOWOV8RVew+
#M N4HftRViNSRGhwCe04D/diCc7FBCSZTGOrYgCfYg1W4yMMIJwYCW2Yg4VYigXoQk59KGEXuvFX9GAIYXy1YDquwr24AaehDcnRqujHNjyJ57ED
#M JYQakCJCg0vowEW4H3fhDLTJZBpbFUP4JzbhGWzEVyg7sXLownwsxULMRRuS2lfCLjyHldiGQYTxlTABZ2Ih7sKlmIq8owVK2I7n8BT+gSOoqg
#M EpIjS4hA7MwwNYhLlok8k0thL24G28hA3YgWGEEyuhHadjIZbgUkxBXu0bxW68jMewGd+gYvzl0YVLsBi340y0IzlaBQfwJp7EK+jDqBqQIkKD
#M S+jEPDyARZiDNplM46piAB9iLV7AhziCivGRxxTMx924GWegA0ltq+BrbMYzeAW9GEEYXwltmI2FWI4FKCDnaIFhfI5urMIHGEAYZykiNLiESZ
#M iPB3A7ZqNVJtNYwr8ERtCHjViNjdiDUYTxkdCO2bgBd+IKzEAbktoVGMZOrMdTeAeHUDX+8piKq7Acv8RpaDVWBQewEY/hVezDqHGWIkKDy2Ma
#M foFf4ZeYgRaZTGMIVDCKMkbxNXqwDq/jCwyianzlMBln4wYsxDxMRxuS2lXBIWzCI3gFX6Fs/CV04BzcibtxASYh52iBYXyGbjyD9zGAqnGUIk
#M KDa8Uc3IrlWIACcjKZxlDGN/gSX6Efe/Au3sZ2HEFFbWhBAeeiiBtxEU5CO5LaFOjHZvwZL2IPympDC07GL7Ac12MGWoxVxgFsxJPYgD6MGkcp
#M IjS4dvwMi7EMF6ADSSZT/6oYxKd4FdtwAN+gD3sxgIrakZBHF87Bdfgl5mEG2pDUnsAAtuBPeBF9KKsNCZNwEe7DIpyJdiRHCwziU6zFaryPfl
#M SNkxQRGlhCB87DEtyLc9COJJOpb4ER9GETVuNtfI0SRjGKqtqTkEcBZ+N63IRLcBLakNSWwAC24E94EX0oqx1tOB23YzkuwWQkY5WxH5uwChuw
#M G6PGSYoIDSyHAi7FctyGOWhTH8K3SzIZKjiIrXger+AzDKCKUNsS8ijgHBRxM+ZhOlqR1I7AALbgT3gRfSirHXlMw7V4EEWchLyxAkP4FGvwDD
#M 7AIMI4SBGhgeVxMor4Na7FNOTVrkAFFQTCWDnkkEdOplmN4p9Yh1XYjIMoI9SHhDy6cC5uwq24CF3Iqx2BAWzBn/Ai+lBWOxI6cRGWYxHOQDuS
#M scr4Cn/DX7ARh1A1DlJEaGCtmIXb8CDmYxKS2hQo4TAOYghVR0toQwFT0YGcTLMJDOMzPIun8CGGEOpLQgum4nLci5sxC21qR2AAW/BnvIA+lN
#M WWVszCLViGyzEFeWMFDuMt/BHrsA8V4yBFhAaVMAHnYQnuxbloR1KbKjiEj9GDPRh1tDym4DzMw6lolWk2gSN4F4/heXyJkvqU0IGf414sxtmY
#M gJzaEBjEO3gEL+CfGEWoHTkUcCmW4TbMRZuxAkN4D49hNXagZBykiNCg8piGX+B+3IAZaFGbAiXsxqt4AZ9i2NFaMBM34A6ciwlIMs2kioN4HX
#M /EaziAqvrVhtOxEIswDyehHcn4CwzhAzyDF/ApDqOqdiS04yzciaW4CBORjFXCLjyHv6IHgwgnWIoIDaodZ+AuLMNFmIikNlVwBB/iBTyHTzGM
#M 8C8JrZiDO7AcF6MDSaaZVHEAr+BhbMRhhPqVxxRcgCKuwzycjFa1oYTd2IgX8Tp2oYRQO1pwCopYjl/gJOSNVcF+rMcfsRGHEU6wFBEaUEIHLs
#M b9uAuno01tCgxjJ17DS3gLfRhF+JeEVszFIjyAeehAkmkmFRzAejyMjehHqF8JLZiG87EQi3AeJiAZf1UM4Ausw9PYhn5U1Y4cJuNSLMXtmIs2
#M JEer4hu8ib9iPfZi1AmWIkIDSpiEy/Eb3IqZaFGbKtiPN/Es3sAuDKLqaG2YgzvxAC5BJ5JMM6ngANbjYWxEP0J9S2jDLNyKX2MBJiKpDWXsx0
#M Y8jlexD2W1I6EdZ2ER7sOFmITkaIEhfIo1eBYfYgBVJ1CKCA2oBdNxLR7A9TgZebVpBF9gDZ7G++hHxVitmIVb8QAWYDJyMs2kggNYj4exEf0I
#M 9a8FM3ATfoOr0IWc2hDox3tYhTXYjhG1pQUno4gHcC2mIW+sMr7C37EKr2EvRp1AKSI0mBwm4RzchkW4EJORU3sCg/gHHkc3dqCEMFYeJ+M6/A
#M rX42TkZZpJBQewHg9jI/oR6l8eU3A17seNOBUtakNgBJ/iaazCxxhGqB0JBVyOB7EQM9FirMAAPsYarMFHGEA4QVJEaCAJrZiFIhbjKsxAK5La
#M U8bXeAuP4xXswahvl8NkXIrluB1z0CbTTCo4gPV4GBvRj1D/EibiQtyHxTgL7WrHCL7AajyFjzCIMqpqQ0IHLsBy3I0z0e7blbEXG/Ao3sDXqD
#M hBUkRoIDlMxsW4B7fjLHQgqT1VDOAzvIjn8A98g6pvl9CBC7AMd+MstMs0kwoOYD0exkb0I9S/hHacgyW4D+ejHUltKOFL/A0v4VPsx0EMooIw
#M /loxB3fgQVyCTiRjBQ5jMx7BS9iDUSdIiggNIqENs3Aj7sMVmIa82jSKPmzA03gT+zCK8O0SJuA8LMU9OAftSDLNooKvsA5/wJvoR2gM7fgZlm
#M AZzscEJLWhgoP4BB9gF7bjfWzHYVSMvxym4Zf4X1yLLiRjBYbxAZ5ENz7HEKpOgBQRGkQe03EZFuMmnI52JLWnikG8j6fwHD7HEMJ/1o6zsBj3
#M 4UJMRJJpFqP4EmvxCLZiEKExtONnuAfL8HNMQFIbAiUcwSEcwhd4Da/iCwwijK+ESbgSv8MtmIG8bzeKPryGNXgTfRhBOM5SRGgACRNwNu7EYl
#M yIAnJqT6CEPmzAE9iEr1Hx37XgVPwS9+NqTEVephkEBvA+VmE1vsCIxtGOM3EXluEidCKpHYEqKihhH/6OJ7AJB1AxvhIm4OdYiiX4Gdp9uyqG
#M sAMb8Dw24yuUEY6jFBEaQA5duBzLcAtmoxVJ7SnjAN5BN9ZhB0YQ/rscCliAX+E2zEKrTDMoYy824HG8gf2oaBytOA23YDmuwBTk1KYqjuBt/A
#M UvYw/Kxl8b5mARfo156EDy7Srox8d4AWvxIY6g4jhKEaHOJbRiNm7EUlyBqcirPVX04yO8gOfxAQ6j6vtJaMfZuBvLcD4mIMk0umF8hmfwND7E
#M IELjyGEqrsL9uAmnokVtCgxiKx7BWnyJUeOvBafhNvwWCzARyXcbxQFswVq8hh0YQMVxkiJCncthMi7GPbgdZ6EDSW0JlLALG7AGb2EfygjfXx
#M 4zcBMewlUoICfTyAJDeA+PYTV2YkRjSZiIS/EA7sActKpNgRF8gqfwND7BEML4asFM3Ibf4jJMRPLdAiPow2a8jI3YiQFUHAcpItS5VszCTViK
#M KzANebWnisN4F6uwDjsxhPDDJEzC5XgQC3EaWmUaWWAIPViJbvSipLEkdGAefo1FmIM2tauMfXgVj+INfI2K8dWCmbgVD+EyTETyn1UxjD5swc
#M vYhJ0YQMUxliJCHUvoxIVYjkU4E+1Iak8Ze7AOK/EWvkHFj9OOM3En7sXFmIycTKMKDKEHK9GNXpQ0loQOzMMDWIS5aFO7AgN4D09iDbZjxPhq
#M wUzciodwGSYi+e+qGMZubMZ6bMIODKLiGEoRoY7lMQ2/wG9RxHTk1aZhfIqnsQofYxjhx8ljGq7CMtyImWiVaVSBIfRgJbrRi5LGktCBi/ArLM
#M YZaFPbSuhFNx5FDwYRxk8LZuJWPITLMBHJ91PFMHZjC9ZhI3oxgIpjJEWEOpVDJ87EbViKi9GJpPYEBvEO/oLnsRujfryETpyPe7AY56IDSaYR
#M BYbQg5XoRi9KGs8EnI0luBfnowNJ7SpjH9bjr9iEQ6gaPy2YiVvxEC7DRCTfXxXD2IMteBkbsRMDqDgGUkSoQwmtOBW/wGJch5loVZsC/XgTf8
#M DL2I+Kn6YNs3AzluJyTEVephEFhtCDlehGL0oaTwtOxc14EFeigJzaVcUhbMaT+Bu+xDCqxkcLZuJWPITLMBHJD1PFCPrwNtZhE3oxgArCT5Ai
#M Qh3KYTIuwmLchrPRiZzaFOjHRjyM9TiAip8mhy7MxxLcitPRjiTTaAJD6MFKdKMXJY0nhy5ci9/hBkxHTu0KDGM7NmAdtqEPQ6g48VowE7fiIV
#M yGiUh+uCqGsRtb8Arewi4cwSiqfqQUEepQK07BDViGazAdLWpXoB8b8TDW4wAqfpqENszBQizFAnQhJ9NoAkPowUp0oxcljSdhEq7C73AzZiCv
#M tlVwGDvwDl7D29iJIVSdWC2YidvwW1yGiUh+nCqG0Ydt2Iit+Az7MIyqHyFFhDqT0ImzsQhLcAE6kdSuwBFswsNYjwOo+Oly6MJlWIaFmINWmU
#M YTGEIPVqIbvShpPAkduBgPYBFOR5vaFqhgEH14C8/h79iDUSdWK07D7fgNFqATyY9XxQgO4HNsxRt4B7sxhPADpYhQRxLacCquwl0o4jS0qm2B
#M w3gDf8ArOICqny6hDadjEe7HxehAkmkkgSH0YCW60YuSxtSGObgT9+MSTERS+6oYwCdYjWfxMYYQTpx2nIW7sRwXYAKSnyYwin7swlt4CW9iD0
#M YRfoAUEepIC6ZhPu7ADfgZJiKntlWwH6/iT3gDh1B1bOQxA7fgd7gSk5BkGklgCD1YiW70oqQx5TEN1+FBFDEdefWhhC/xMlbhXRxEGeH4S+jE
#M JXgQd2AOWh0bgSoGsB2v4Flswzeo+AFSRKgTCRNwNu7EXbgAXcirfSXswHN4HP9AP8Kxkcd03ITf4xpMQpJpJIEh9GAlutGLksaUMAkXYykW4Q
#M y0Ial9FRzAVqzD3/ExDqHs+EuYjGvwf3AjpiHn2KrgG2zDs1iH7RhE1feUIkKNS0jIYwouw1LchNloRVLbAsP4EE/gWXyOEYRjI4/puAm/xzWY
#M hCTTSAJD6MFKdKMXJY0poQ1n4A4sxTxMQk7tCwxjHz7A3/ASPsEgwvGVUMD1WIEiupAcW4FR9OHvWI03sAejCN9Digg1JIccEpJ/yaMNk3A6rs
#M PtuARdyKt9gSH8AyvRjZ0oOXbymI6b8Htcg0lIMo0kMIQerEQ3elHSuFpwMq7FMlyHGWhVH6oYxX5swhPYgH0oO74SCihiBYooIDn2qhjEZ3gB
#M z+J9HEHV95AiQg1IyKMTkzEBCTl0YBpOwzm4AhdjBtqQ1L7AALZiJdZiF0YdO3lMx034Pa7BJCSZRhIYQg9Wohu9KGlcOUzE+ViMRTgPnUjqQ2
#M AIn/D/2IPT9yboRFHA7y9pk5YuoIAKCqKo1A1R3BixKKKgIKAUZJxxZrjneP+qe5+ec2fmWBSlLh1xK4pKVXTUuuEILlXELaAQaZM2+d0P82Ee
#M H+ygkJQk5H31Yiv+gRyi8gloRyfuRyfaEZTHGDLYiQexA99gzC8QYoxOsoAGTMYcXIipaEACrZiBczATMzEFaQTVoYCDeAWbsR1fY0zpJDEVS7
#M EJi9CKoK6WRAxjED3owxDyalsjzsQSbMD1mIqk6jGKfXgK/4M3kUVUPgHt6MT96EQ7gvKIyOJNbMaT+AKjfoEQY3SSNWAK5uEGXIOz0IAE0mhH
#M O5qRQhJB9RjFF3gGD+EN/ICi0kliKpZiExahFUFdLYkYxiB60Ich5NW2BFpxJdZjBWYhpXoU8C124AG8jAMoKJ+AdnTifnSiHUF5RAzjXTyIJ/
#M Apcn6BEGN0EiXQhnm4GUtxCSYj6Z8SSCKJgKD65PAJHsMWvIdhRKWTxFQsxSYsQiuCuloSMYxB9KAPQ8irbQEpnIdVWIfL0IKgOhRxGG9hC57C
#M Z8grn4B2dOJ+dKIdQfnksAePYyvex4+IjiHEGJ0kASnMws1YhYWYhpSfCqpbDnvxKLbgA4wgKp0kpmIpNmERWhHU1ZKIYQyiB30YQl7tS+J0LM
#M JGLMEZaFAdInLYiz5sxXvIIiqPgHZ04n50oh1B+YzhO7yEh/AivsWYYwgxRidJAu24AnfjNpyLJgS1JYe96MUW7MYIotJJYiqWYhMWoRVBXS2J
#M GMYgetCHIeTVvoAmzMNa3IWLkEZQHcbwNXZgC3biO4wpj4B2dOJ+dKIdQflEHMFubMWj2IMRxxBijE6CgEacg1uwDldjCpJqS0QOH6EXj2A3co
#M hKJ4lpuAV/wvVoRVBXSyKGMYge9GEIeaeGRpyN5bgXV6IVQXUoIov38Bj6sAcjiEovoB2duB+daEdQXqP4EtvwV/wdRxD9GyHG6CRIYjIW4C7c
#M hnORQlBbivgR7+AR9OET5JRWA2bgNtyHhWhBUFdLIoYxiB70YQh5p4YkpuNG/BY3YCqSqsco9qMfm/EavkdR6QW0oxP3oxPtCMqrgO/Qj//GKz
#M iE6N8IMUYTLIkWnIebcScWYDKSas8YvsGL2IKX8S3GlFYaF2At1qEDTQjqaknEMN7FQ/gbPsEIotqXQBvmYy1W4Dw0IagORRzG63gAz2A/RpVe
#M QDs6cT860Y6gvIo4iJfxZ+xABgX/RogxmkABTZiNxbgN12IGUghqS0QOH+FRPIrd+BFR6QRMwgL8DrfjbDSqq0Uj2Iun8TTewXfII6ptASnMwj
#M LcjYWYjKTqEJHDR+jFI/gQI4hKK6ANN+I/sQRTEJRXRBZv40E8iSHk/RshxmgCJXE6rsFadGIWmpBQeyKy2IU/41l8hTGlFdCK6/An3ILpSKqr
#M RWM4gA/wCl7EIL5BHlFtS2IKrsUG3IKz0Kh6jOErPIcH8Bp+QFFpBbTgWvwBt+IMNCiviBz24jE8jA8wjGgcIcZoAqVwDlZgPRagHQm1qYiDeA
#M HdeAk/ICqtgFYswiYsxVQk1dWiiDx+wCd4CdvwFg6ioLYFTMJlWI9VmIMUgupQxA94HT14FvsxqrQC0piHu7AaF2ESgvIaxT48jc14A4dRNI4Q
#M YzRBAppwKdbjTpyPFILaNIp92Ia/4k0cQVRaAa1YhE1YiqlIqqtVEWP4AW+hF09jCHlEtS2N87EKd+EytCKoDhHD+Ae2ohf/QA5RaTXgTHTibv
#M wG09GovAr4DjvxIHbgG4wZR4gxmiABrbgOf8QyTEdSbYoYwfvYgsewFzmlF9CKRdiEpZiKpLpaFpHDx+jDVryLLKLalsQ0LMJ6LMGZaFA98vgU
#M T2Az3sUwotJKoAUduAO3owNtSCifIrJ4Gw/hSQwhbxwhxmiCBExGJ/4DnZiMoDYVcAivowfPYD/GlF5AKxZhE5ZiKpLqat0YvsUO9OBlHEBBbQ
#M toxoVYjTXowCQE1SGPIfShB4MYRlR6jZiOa3AHbsS5aEZQHhHD+ABb8Cg+Rs44QozRBEliOpbhT7gWrQhqTxHD+Aw78Chex0EUlF5AKxZhE5Zi
#M KpLqal3EIbyGv+JZfI0xta8B07EY67EY09GgOuQxhD70YBDDiEovoBln43rcjkWYiUYEpRcxgt3Ygl7sRc44QozRBAhI4XysxnpcgiYEtWcM3+
#M IVPIaX8QVGEJVeQBsWYROWYioS6mpdxI94HX/B09iPMbUvoAUX4y6sxgVIqw55DKEPPRjEMKLySGASzsVSrMFVmIyE0osYwW5sQS/2ImccIcZo
#M AiTQiiuxASswC41q0yg+xzY8iLdwGEXlkcRpWIw/4EacjoS6WhfxI97AX/AU9mPMqSGNOViFDbgMzQgqXx5D6EMPBjGMqHySmIwFWIdbMRspBK
#M UVMYLd2IJe7EXOOEKM0QRowJlYgg34DU5HUu2JyOMTPI6H8B6GEZVeQDPmYBnuxgK0IaGu1kUcwd/xV2zDlxh1akhhNlZiI+ajGUHly2MIfejB
#M IIYRlU9ACufiVqzFlZiCpNKKGMFubEEv9iJnHCHGqMwC0piLO7EWl6IFQe2JOIL38DAex8fIKb2ABpyB67AKnTgHKQR1tS5iBO/hYTyBvRhBVP
#M tSmI2V2Ij5aEZQ+fIYQh96MIhhROWVxGRcidVYhjloRlA6ESPYjS3oxV7kjCPEGJVZAu24EuuwHLORUpuKOICdeADP41sUlF4C7bgUK7Ac89CK
#M hLpTxSj2YTt68Rq+w5jal8JsrMRGzEczgsqXx6d4ApvxLoYRlVdACrPQiVW4DmegQelEjGA3tqAXe5EzjhBjVGYNOAM3YQN+g9ORVJvy+ALb0I
#M O3kEVUWgFpnIdbsBJXYioa1J1KB/zY2QAAIABJREFUisjiA/ThcXyIEUS1LYXZWImNmI9mBJUtYhgfohdb8RFGTIwE2nARbscaXIwmBKURMYLd
#M 2IJe7EXOOEKMUZk14hzcjo1YgFYEtaeILAbxMJ7Ep8gpvSROxyJ04UbMQApB3almFPvRjwfxKr5HUW1LYTZWYiPmoxlBZSviEF7HA3gWX2LMxG
#M nAdNyMP+J6tCEojYgR7MYW9GIvcsYRYozKLIVZWImNmI9JCGrPKL7CdjyEV3EABaWXxnlYhXW4DC0I6k5FRXyP1/EQnsU+jKptKczGSmzEfDQj
#M qGxFHMAO/DdewvcomjgB7bgef8RSTENSaUSMYDe2oBd7kTOOEGNUZimci1W4B5ejGUFticjhH+hFLz7EMKLSCmjG5diIlTgXKXWnqogj+ABb8S
#M j2IKe2pXAuVuEeXI5mBJWtiAz60Y0BHEY0cQKacSk24E7MQVppRIxgN7agF3uRM44QY1RGAWlciNVYhw40IagtEVm8jc3YhiHklV5AC67C77AC
#M M9Gg7lQVkcMe9OJhfIgRRLUpII0LsRrr0IEmBJWtgAz60Y0BZBFNrBRm43ZswBVoRXDiIkawG1vQi73IGUeIMSqjBFqxAOtxO2YhpfYUkMEANu
#M MFfIMxpRfQgoX4PZZjBhrUncpy2ItebMFujCCqTQm0YgHW43bMQkrlKyCDfnRjAFlEEyuJabgB9+BGTEeDExcxgt3Ygl7sRc44QoxRGSUxDZ24
#M F4txGpJqTx5DeApb8BYOoaj0AlqwEPfhNsxAg7pTWQ578Ri24H2MIKpNSUxDJ+7FYpyGpMpXQAb96MYAsogmVkArLsc6rMQcpJ24iBHsxhb0Yi
#M 9yxhFijMokII3zsBJduAyTENSWiB/xHrbiCexFDlHpBbRgIe7DbZiBBnWnsjw+xd/wEN5BFlFtSmEOVmEDLsMkBJWvgAz60Y0BZBFNrIA0LsRa
#M 3I15aEJwYiJG8AEeRi/2ImccIcaoTJKYgmvQhVtwNhrVngIOYic243l8gzHlkcBkXI3fYRnORIO6U9kYvsJ2PIhXcQAFtSegGVfgt7gDs5BSHQ
#M rIoB/dGEAW0cRL43zcibtxMVqQQHD8CjiC9/EIHsfHyBlHiDEqkxRmYzm6sADtSKg9Y/gGz+EveA2HUFR6Ac04G4txF67DVCTVncqK+AG7sBnP
#M Yj9G1Z6AVlyLP2EZpiOpOhSQQT+6MYAsoomXwiwsxQpciuloQSMSfr0ijuArvIMn0Y/PkTeOEGNUBgFN6MA6rMEFSCOoPWPYj6fxZ7yBHxGVXh
#M JTsRB34Cach2Yk1J3KIo5gED34G4aQV3sCWrEIm7AUU5FUHYrIYDu6MYBDiCZeA07HxViADszD+ZiOJiT8Ojnsw+vYhdfxPg5gzDhCjFEZBEzC
#M FbgHd2A2UmpPxCg+x5N4AG/jCKLSa8TZWIYuLMQUNKg71UWMYDcexqPYgxyi2hLQhuuxCUsxFUnVoYiDeAl/xg4cQMHEC0hjMqbjHCxAJxZgOh
#M r8chFHMIhe7MBnOIgconGEGKMySGAKrsE9uAUz0Kj2FHEY7+NxPI49yCEqvRRm4Q5sxHy0IKirI4/P8SQexNvIoqi2BEzGb/An3ISpSKgOEYfx
#M FjZjGz7HqJMjIIlGTMHlWI3bMBsp/xQcW0QWr+L/YTu+wRiK/o0QY1QGDZiBm7EB1+E0JNWWiDyGsB2PYxcyGFMeKZyLldiIy9GMoK6OAg7gRf
#M wVL+MAxhDVjgaciZtxL67HZCRUh4gR7MGjeBgfYgTRyRPQjA6swR04D2kk0YgkgvFFZDGAbvQjg4JjCDFGZZDCHKzEelyOFgS1pYCDeAO9eA6f
#M I4eo9ALSmIvV6MLFaEJQV0dEFm9iC17EFziMPKLqF9CCebgTqzEPzQiqRx6f4QlsxjsYRnRypTEbS3ADZqIJkzEDU9CI4OdFZDGAbvQjg4JjCD
#M FGZZDGXKxGFy5BE4LaETGMj/E0HsMgfkBReQS0Yj7W4w6ci5S6un+KyOEz7MTreAd7cAB5RNWtAdPwG3ThRpyJRtUljyH0oQeDGEZ0ciUxBXMw
#M G21owVwsxsVoRcLPi8hiAN3oRwYFxxBijEosII0LsQZ3owNNCGpDxCi+wat4AjuwD3lE5ZHAabgBv8cSTEVSXd2/FJDFfuzBLuzEO8hgTHVLYR
#M ZWYD0WoA0J1SWPIfShB4MYRnRyBTSgGc1oQCuuwj24Aacj4edFZDGAbvQjg4JjCDFGJZZAGy7FaqzEBWhSO4o4hPfQh6fxEbIoKp8GnIlluA/X
#M oA1BXd2/RBSRw0F8hH704QOMIKpeaZyP1ejCJWhGUF3yGEIfejCIYUQnX0BAQEArrsUfsBTT0eDnRWQxgG70I4OCYwgxRiWWwix0YgWuxww0qg
#M 1FDONzbMdjeAMHMaa80jgfa9CFS9CEoK7uaBF5fIsX8N94BVlE1SuNuViLLnSgCUF1yWMIfejBIIYRVZaAZlyO9bgdc9CM4GgRWQygG/3IoOAY
#M QoxRCQVMwpXYgKWYjRYkVL8ihvEldmEbXsY+5BGVTwKtuBIbsQJno1Fd3fiK+AEv4v9gBw4hql5pXIC1WIcONCGoLnkMoQ89GMQwosrTiLOxBK
#M txHc5Ao6NFZDGAbvQjg4JjCDFGJRTQhsX4X1iC05BU/SJy2I/X8Cx2YghHUFQ+ASmchSW4B9fhNCTU1Y0v4jB24v9iOw6iqDoFNGEe1uIuXIQ0
#M guqSxxD60INBDCOqPAm04EKswCpcilYk/FREFgPoRj8yKDiGEGNUQgHt6MT96EQ7gupXwA94E49jOz7FjygorwachiuwErfifDQhqKsbX8QRvI
#M UH8CS+wCii6pNAGxagCyswGynVJ48h9KEHgxhGVJkaMB2L0IVOnIkGPxWRxQC60Y8MCo4hxBiVUEA7OvG/cSPaEVS3iFHsw3PYgtfxPQrKK6AZ
#M 52M5VmE+JiOpru7Y8vgM2/AI3sIhFFWfJKbhRvwWizEVSdUnjyH0oQeDGEZUmQJaMR/rcQfORcpPRWQxgG70I4OCYwgxRiWUwBTchP/AYrQhqF
#M 4RBXyPd9GHbdiLEUTllcQUXIMuLMXZaERQV3dsBRzELmzBc/gSo6pPA87Crfg9rkYbguqTxxD60INBDCOqTAFN6MA6rMEFSCP4l4gsBtCNfmRQ
#M cAwhxqiEGjATy/F7XIUWBNVrDIfwEZ7HM3gbB1FQfo2YiVuxAVdjMhLq6n6ZiCP4AFvxKPYgp/o0YAZuw31YiBYE1SePIfShB4MYRlS50jgPK7
#M EWl6MNCf8SkcUAutGPDAqOIcQYlUhAEzrQhTW4AGnVq4gs9uB5PIe38S1GEZVXQBrzcDfW4iKkEdTV/TIROezBo3gYuzGCqLo0YAaW4/dYiBYE
#M 1SePIfShB4MYRlS5GjAd1+JO3IRzkELwTxGH8Qq60Y8MCo4hxBiVSEAbFuJe3IYZaFSdIkaxDy/gCezC18gjKr+AFlyDP+BWnIkGdXW/Tg4f43
#M FswXsYRlRdGjETt+N3uBKTEFSfPIbQhx4MYhhR5QpowmzchLtxNaYg4Z8iDmEn/gvbkUHRMYQYoxIIaMCZuBHrcQOmIqk6FXEYg+jFU/gEw4gm
#M RkA7FuM/sQRTENTV/Tqj+AJP4yG8gUMoqi5pzMVadKEDTQiqTx5D6EMPBjGMqLIl0IYrsA7LcS7SCCgggxfwZ+zEQRQdQ4gxKoEE2nEp7sAKXI
#M RJSKg+ESP4As9jK3bhIAomThJT0In/xA1oR1BX9+sUcACv4kE8j68wqnoEtGIh7sVtmIlG1SmPITyBHryDYUSVL4VzsAx34WqchgTyGMLf8BAG
#M kUV0DCHGqAQacBZuQheux1Q0qD4ROXyNN/AkXsDnyCGaGAk04xzcjI1YiBYEdXW/TsQRvI+teBx7MYKoOiQxHTfjPlyPyUioPhE5fIzH8RDexw
#M iiypdAO67AGizHeUjhCN7BI/gbPkEO0TGEGKMSSGEO7sAGXI4WBNUlooAM3sQ2vICPkUXRxGnEGViI5ViK85BWV3d88vgCT2Ez3kQWRZUvIIW5
#M uBPrcQmaEFSfiB/xDh7GE/gUOdUhIIVzsBR3YSHa8B0G8DBewjcY8wuEGKMTFDAJF+NurMYFSKseERFF/IiP8DSexHs4hIKJlcZcrMCdmI/JSK
#M qrOz5FHMAO/Bkv4iCKKl8CbbgSG7Acs9BofBER0fgCAoKJVcT3GMBf8Dy+RUH1SGAy5mMNbsEU7MFzeAa78SOKfoEQY3SCEjgNi/Bb3IzpaFAd
#M isjjCIbxNXbhKezC1xhDNHECmjAPd2MNLkQTgrq64xNxCAPoxnZkUFT5GnAmluAeLMLpSDpaRBE5DGMM0dECGtCENJIIJkYRGWzHf2EnDiGqHg
#M GNOBtLsRLteBXb8S4yGPULhRijE9SIs7Ecv8VVaEVQ+SKGsR8f4yt8jr/jLXyJEUQTK6AJHejCGlyAtLq64xeRxQC60Y8MCipfGudjFe7GZWhB
#M cLQifsQ+fIaDKDhaEu2YjVloRdLEKCCDfnTjFRxGVF0SaMN83IbT8CIG8A1yiH6hEGN0AgKacDG6sAZzkVb5IkbxFXbheezBd/gKGeRQNPECmt
#M CBLqzFXKTV1R2/iCwG0I1+ZFBQ2QIm4RKsw504H2kERxvFV3gFL+BT5BwthdnoxG8wE40mRgEZ9KMbA8giqj4pzMQ1OBNv4R0cRtGvEGKMTkBA
#M C67GfbgNZ6FBZYsYQwaDeArbMYRhjGIM0ckR0IQOdGEt5iKtru74RWQxgG70I4OCypbAFFyDDbgFM9HoaBHD+AiP4wnsRc7RmjAPa7AK5yFtYh
#M SQQT+6MYAsouqTQBvOx3R8jk8xguhXCDFGJyCgFddjE5ZiGpIqWwHf4308i+fwAQ6hgOjkCmhCB7qwFnORVld3/CKyGEA3+pFBQWVrxEzcgvW4
#M FlOQcLQifsAu9OA57MeYozWjA11Yg7lImxgFZNCPbgwgi6j6BKQwDZNxEBnk/UohxugEBLRiETZhKaYiqXIVMYyP8Rz+hkEcwBiiky+gCR3owl
#M rMRVpd3fGLyGIA3ehHBgWVK6AZF2EN1mAemhEcbQz78Rz+B7twCEU/FdCEDnRhLeYibWIUkEE/ujGALKLqlEQLmjCMIyj4lUKM0QkIaMcibMLN
#M mIqEyhSRw368gj7sxJfII6oMAc24GF1Yg/ORVld3/CKyGEA3+pFBQeVKYDKuxT1YhrPQ6GgRw/gQvejFRxhB9FMBTehAF9ZiLtImRgEZ9KMbA8
#M giqk4BDUiigDFEv1KIMToBSZyOTtyHxTgNCZWniBy+xpt4Bi/hU/yIosqRQDuuQBdWYDZS6uqOX0QWA+hGPzIoqFwNOAvLcC+uQTsSjlbAd3gZ
#M D2EHvsGYowU0oQNdWIu5SJsYBWTQj24MIIuoegUERETHIcQYnYAUzsHt2IAFaENQWYrIYT/eQj9exifIoqByBKRwNpZgNa7HNDSoqzt+EVkMoB
#M v9yKCgcjXhQtyFu3ERmhAcLYe9eAKP4H1kER0toAkd6MJazEXaxCggg350YwBZRKewEGN0nAKaMA/rsAYXoAlB5YjIYT/+jn7sxCfIoqCyJNCG
#M BbgLyzAHkxDU1R2/iCwG0I1+ZFBQmQIm4Sr8HssxE42OFnEE7+BB9OEz5BEdLaAJHejCWsxF2sQoIIN+dGMAWUSnsBBjdJwCmnE57sEqnIuUyj
#M KKb/A6nsHL+ARZFFSWgEachZtwD67DFCTV1Z2YiCxexX/hWXyHgsoU0I7r8SfcjGlIOloB3+NVPIh+7MeYnxfQhA50YS3mIm1iFJBBP7oxgCyi
#M U1iIMTpOAc2Yj41YidlIqRwFHMa76MOz2IPDKKgsAUlMwcW4HStxIZoQ1NWdmIgjeBN/xTbsw6jK1IDpWILf4TeYgoSfishjCM9gK/6O71H08w
#M Ka0IEurMVcpE2MAjLoRzcGkEV0CgsxRscpYBLm47e4A7OQUhkKOILP8AIex99xEGMqS0ASk3ERbsQyXIHT0aCurjRGsAe9eAS7MYKosiTQhnlY
#M gVW4GC0IfqqIw3gbW/EUPkEO0c8LaEIHurAWc5E2MQrIoB/dGEAW0SksxBgdp4A2XIWNWI6z0ejkK+IIhvAqnsUr+BI5RJUjIIkpuAiLcRPmYx
#M pSCOrqSmMMX+M5/A9eww8oqhwBKczCEtyJazAdjY5WwLfYgQfwMg6gYHwBTehAF9ZiLtImRgEZ9KMbA8giOoWFGKPjlMQ0LMYG3IjpaHByFXEE
#M n+MV9GMXvsAwiipHQBKTMQ+duBmXYhpSCOrqSqeIQ9iFzXgWX2JU5UhgMhZgDW7FHDQjONoo9mEbHsCbyCIaX0ATOtCFtZiLtIlRQAb96MYAso
#M hOYSHG6DilMAvLsR5Xog0JJ08BR/AFXsUzeB37MIyiyhGQxGRciE7cgssxFY0I/j97cMIlZXkoCPh5v6qu6oUdEZBNBBWjoOKGW4KgRCUKIi4x
#M MTeZM/Oz7nDv4OTGiYl7VJR2p43aqKi4gew0As3W1WtVfe+cM5wzHg8a6LaXovt7nkxmcEX04Gs8h2fwJboR1YYCZuMurMN1mIScM0V04ys8g6
#M fxDXoR/bSAeizCeqzFAhQNjyra0YwNaEEJ0RgWYowGqIhLcD/W4xdoQDAyUnRiH97HZryP/ehBqrbkMBGX4XbcgSWYhjoEmczQKKMNzXgK7+MY
#M qkZeQAOW4BHci3koIDhTFe3YgifxJo6g4l8LqMcirMdaLEDR8KiiHc3YgBaUEI1hIcZogIpYgLV4EFegHsHwi+jCPryHzfgA+9GNVG0JaMRCrM
#M SdWIxpKCDIZIZOilP4GM/iVexCN6KRFTABt+BPWI6pSJwpogc78AKexnZ0IfrXAuqxCOuxFgtQNDyqaEczNqAFJURjWIgxGqAiFmAt1mMR6hEM
#M vzLa8C5exj9xAF1I1Z48puN2rMMyXIgCgkxmaEX0YT/ewgv4Jw6jbGTlcCFW4t9wI8YjOFMV7XgPf8MbaEPZ2QXU4wo8iLVYgKLhUUU7mrEBLS
#M ghGsNCjNEABBSxAGvxIBahHsHwiujGZ3gKL2MXupCqPQFFXI4HsAaXoQFBJjM8UpTwNTbheWxHCamREdCIhbgP67AI9Qh+KKIXu/APPI1PUULq
#M 7ALq8Qusx/1YgKLhUUU7mrEBLSghGsNCjNEABDRgER7AGlyKesMvooT38Z/YjMOoqE0BTViKx7EKFyEvkxleFRzHh3gab2E/upEaXgEFTMcyrM
#M HtmIE6Z6riJD7G09iEPehDdHYBjbgSD+E3mI+i4VFFO5qxAS0oIRrDQozRACSYhOvwIO7CHNQZfhEd2IL/wOtoR1VtChiHZfgjVuIC5GQywyui
#M D/vxLjbhAxxAN1LDJ4fJWIJ7sRIL0YjED6XoxLd4Ay9hK46h6twENOEqrMdqzEcBwdCroh3N2IAWlBCNYSHGaAAKmIO78CCWYhISwy/FMbyN/4
#M W3cRyp2pRgIm7Bv2E5piKRyQy/FF3Yi/ewGR/gIHqQIhpaAfWYj1W4D1djEnLO1IcDeBP/wAc4hF5E5yagHpfjftyHRWhEYuhV0Y5mbEALSojG
#M sBBj1E8BjbgaD+MezEMBwfArYz9ewZPYihJStSVBDgXMwK/wCG7ARCQymZFRRRf24p9oxkdoQyfKiIZOHpNxA9ZhBWahDsEPRZTwCZ7CK9iLHq
#M T6pw4X4Xbch5swAwUEQ6uKdjRjA1pQQjSGhRijfsphCm7H47gNU5AYfhFd+AJP43nsQA+i2hCQoAETcQEuw3Isx3zUI8hkRk4VXdiHrXgP2/At
#M 2tGLaPDlMA4LcSd+g8UYj8SZKjiCN/FfaMExVPVfgnFYgF/iLlyNaSggGDpVtKMZG9CCEqIxLMQY9UNAERfjXjyExWhEMPyqOI738Fe8jkMoqw
#M 0BOYzDXFyOhbgcSzAf45GTyYy8FN04jG/Qii34BIfRh2jw5DAOF+MWrML1mI46Z4rowjd4Ac/iC3QhGpg8xmMhfokVuBrTUIdgaFTRjmZsQAtK
#M iMawEGPUDzlMwvV4EHdiNuoMv4gy9mIT/oatOIXUyAvIYTwuwc1YhgWYjqloRF4mUztSlHEKu/AuNuMTHEEfop8vhybMx81YgeswE/UIzlTBEb
#M TgabyFNpQNXEAOE3ApVuBuLMZEJIZGFe1oxga0oIRoDAsxRv1QwByswoNYiolIDK+IKrqwHc/iBexAL6KRFZDDeCzAbViOxZiGIvJIZDK1J6KK
#M DnyDt/E6PsNR9CBFNDA5NOFi3IoVuBYzUY/EmVJ04iu8hH9gO0pI/TwBOUzBjXgId2Am8oZGFe1oxga0oIRoDAsxRucooIhL8QAewOWoRzA8Il
#M L0oAtH8RGexbv4DhUjL4cJWIDbsBJLcCEKSGQytS2iilPYiS14F9txECVUEPVPDuMwD7fgTizFDBSROFNEH/bjTbyA93EYZYMjoAlX41Hcizmo
#M MzSqaEczNqAFJURjWIgxOkcB9bgCD2INFqJo+KToxAF8i734DFvwDbqQGlkJxuES3I47cS0uRAFBJnN+iKiiA7vxCVrRih04gQqiswvIoQkXYx
#M lW4nrMQBGJM0VUcRyteBpvYB96EA2OgAYswW+xGnNQMDSqaEczNqAFJURjWIgxOkcBjbgK63EfLkbR8KngMN5DM77EIbThFCpGVkARs3Ar7sVN
#M mIEigkzm/BJRRRcO42tswTv4GidQRoroxwUUMB5zcSPuwFLMRD0SZ4qoogPf4DW8gM9RQmrwBDRgCR7FasxFwdCooh3N2IAWlBCNYSHG6BwlmI
#M wb8BBW4iLUGT5l7MMreAqfogNlpIhGTkAeU3EN7sEKzEcDEpnM+StFH47hS7yDf2I3TqATZUQ/FFDABViAa3AzlmA66pE4U0QVHdiJd7EZrTiC
#M ssEV0IAleBSrMRcFQ6OKdjRjA1pQQjSGhRijc1SHi7ASD+MGTEJi+PRhH17EX7ANXYhGXg4TcSXuxEpcgYnIyWTOfxFlHMcObMMO7MdhdCH1Qw
#M macAmWYjEuwVQUkDhTRBUd2IF38To+wXfoRTS4AhqwBI9iNeaiYGhU0Y5mbEALSojGsBBjdA4CGnA51mANLkc9guHTh714EX/BNnQjGnlFzMMq
#M 3IerMQV5BJnM6BBRQQlHcRiHcBhdSP1QgkbMwkLMxDjkEZwpoooO7MTbaMY2HEYfUoMvoAFL8ChWYy4KhkaKdjRjA1rQgWgMCzFG5yCHqViGh7
#M AcM5A3vPqwFy/iL9iGbkQjK6ABi/EwVmMeiggymdoQERH9awEBwY+LSFFBL7rQhTKiHwqoQxPGo4gEwQ9FRFTRgW/xLjbjYxxGH6KhEdCAJfgt
#M VmMOCoZGimN4G/+Jd3AcqTEsxBidgyLmYzXWYTGakBhefdiLF/EXbEM3opEV0ISl+B3uxkzUyWRqQxW96EYZ0ZkCEhRQRB45BARnioiISBER/V
#M BwWoIcgjOlKKMbHdiH9/EGPsZ36EU0dAKacDUexb2YgzpDI0UHtuJJvIr9KCMao0KM0VkENOJqPIZ7MBsFw68Pu/Ei/oLP0I1oZAU04To8jlWY
#M ibxMZuRFdOMgvkU7Ks6UoIjJmIZJmIBG5BEQDK4UvTiCPdiNr9GKz3EYvYiGVg5TcCMexh2YibyhEdGLXXgFz2EbTqBqjAoxRmcRMA434Y9YiW
#M nIGV4puvAVnscz+Aq9iEZWwDhcj99jFWYgL5MZeVUcw4d4FV+jx5kSNGI65mAO5mM2pqAReQQEP1+KXrThY7yHL7AfbTiBPkRDK0EjFuAurMYS
#M TETO0KniOD7Bi3gN36IL0RgUYozOImAcbsafsAJTkTN8UvTiEN7DC3gHbSgbeQkmYRkewwpMQ14mM/Iq+A6b8V/4GJ3OFFCHCZiCmbgMi3Ap5m
#M IyGlCHBEH/RESk6MVhbEUz3sM+dKIPVURDrw7TcTvW4GZMRwHB0InoQxvext/RgqOoGoNCjNFZBIzHMvwJKzAVOcMjRS8O4SO8hnewC11IjayA
#M OlyEFXgIN2AyEpnMyKugDZvwBFrRiehMATkU0IhpmIPL8Atcgrm4EA0ISJBD4qdFpKigFyW04wu8iRbsQieqiIZHQBOuwFqsxkI0IDH0UpSwDU
#M /hH9iDPmNQiDE6iwQTcCv+iF9hKhJDL6IPh9CKzdiCXSihauQlGI+rcB/uwUI0IMhkRl4FbdiEjWhFJ6KfFpCggEZMwSxcimtxBSYhjwZMQD0S
#M Z4qooAsncQT7sRefYxv2oISq4RNQhxm4HetxC6YiZ/j0YQ9ewP/Bp+hCNMaEGKOzyONCrMRjuAkTkRh6VZzAx/gHXse3KKFq5AXU4SIsxwO4CV
#M ORl8nUhgrasAkb0YpORGcXkCCHBszAIszHBBQwCbMwGTkEP5SiB0dxAPuwBwdxGO3oRtXwymMKrsG9uAvzUY9g+FRxDG9hI97BcaTGmBBjdBZF
#M zMdqrMdVaEIw9HqxBy/jGWzDCVTVhgTjcBXW4B4sQAOCTKY2VNCGTdiIVnQi6p8c6jEJ41GHOkzADExAzpkienEc36Edx9GFPlSRGl4JmnA5Vu
#M FuXIUJyBleEZ3YhifxMvagD9EYEmKMzqKAi7Ea67EETQiGVkQJW/FnvIoDKCOqDXWYgTuwHjdhKnIymdpRQRs2YSNa0Ymo/xLkkCAgoIBGFBD8
#M uCp60Y0+VJAiGn4BBczG7ViNZbgQdQiGXx/24TU8g604hooxJMQYnUUO03AHfoebMQmJoVXFEbyOjWjBKaRqQ0ADrsA63IeFqEeQydSOCtqwCR
#M vRik5EP09wWkCC4KdFRKROi0ZODpOwFGtwB+ahAYmRkeIUPsNLeBVfoYTUGBFijM4iYAJuwb/hDkxFztDqxbd4Dn/FdvQgqg05TMEy/BbLMQ15
#M mUxtqaANm7ARrehENPYEFHExfo0HsAQTkDNyIso4gg/wHN7EAfQhGgNCjNFZBDThejyOVZiBvKGR2MKxAAAgAElEQVQT0Y1teBIvYC/61IYEjb
#M gEd2EtlmAcEplMbamgDZuwEa3oRDT25DAJN2A9VmAW6hCMrIge7MIreBqf4hRSY0CIMTqLgHpcgYdwPxagaOhEdGIrnsArOIiK2pDHdNyMNbgN
#M F6EOQSZTWypowyZsRCs6EY09BczF3ViPazAeidpQxXF8iKfxOvajF6lRLsQYnYM6zMY9+C2uQROCoRHRiQ/xBDahDRUjL6AeC7Aaa3AlxiGRyd
#M SeCg7hNfwZW9GFiBRVpIhGt4B6LMJ63I+FKCKoDRF92Iu38DK24hB6kBrFQozROchhKpbj97gFk5AzNFKcxD/xZ2zGYVSMvASTsBQP4i7MQUEm
#M U5uqOIIteAHb0Y0U3TiODlQQjV4BDViMR7Ea81BQW1J0YhfeRTM+Qht6EBGNQiHG6BwkGI+lWIcVmIcGJAZXih7sx1v4Oz7AcVSNvALm4i6sw1
#M JMRE4mU5tSlLAD23AQfSjjO3yKb3AKVaNXQBOuwaO4B3NQp/ZUUcJutKAZH+MoelFGBdEoEmKMzkFAAbNxK+7GTbgIRQSDI6KMQ/gAr+Ad7EE3
#M opGVYDyuxXqswlwUEGQytSmigg4cRzdS9GIPNmMz9qDP6JXDZNyER3AHZiCvNlVRwh58gA+xD4exH+0oIxolQozROUrQhIuxAvfjGkxCYnBElP
#M ApnsVr2IkSqkZeHS7CXXgY12MiEplMbYtIUUXqtAoO4VX8GR+hC9HoVIdZuAsP4XpMRKJ2VdGFQ9iP77AdzfgMHUiNEiHGqB9ymIxleAzLMQ15
#M gyPFcbyDJ/A22lEx8gIacSUexG9wCYoIMpnzS0TEcbyJf8c76EA0OhUxH/dhPa5EI4LalqKMHpzEB/gz3sJxVI0SIcaoHwLG4Xr8HqswA3mDI0
#M U7XscGtOAUopGXw1TcgkfwK0xDXiZzforowDv4d7yBE0iNTkUswBqsxxWoR1D7IiI68E/8J95AO6pIERGdx0KMUT8ENOE6PI5VmIm8wVFFO5qx
#M AS0oIRpZAfW4BPdgLRZjHBKZzPkpogtb8QRexkFUjE5FLMBarMci1CM4P0R0Yiv+ii04gh50owdVROepEGPUDwFNuA6PYxVmIm9wVNGOZmxAC0
#M qIRlYOk3A91mElZqOAIJM5f/ViB57FU/gSPYhGl4AiLsVarMMiFBHUvhRVdONbbMFnOIB9aMMJ9CI6T4UYo34IaMJ1eByrMBN5g6OKdjRjA1pQ
#M QjSy6jALd+IhXI9JSGQy57cyDuIl/G98hC5Eo0tAE67COvwGl6Co9qXowkl04CTasB9f4SPswHGUEZ2nQoxRPwQ04To8jlWYibzBUUU7mrEBLS
#M ghGjkBDbgca7EGl6EeQSZzfqugDa/gCbSiE9HoksNkLMMjuAPTkVfbIvqwD9uwH93oxXF8iy9wEN1IncdCjFE/BDThOvwev8ZM5A2OKtrRjA1o
#M QQnRyEkwETfiMazEdORlMue/CtqwCRvRik5Eo0seF2IFfodlmIBEbUtxEq14HtvQiRS9OIET6EbVeS7EGPVDQCOW4ve4Gxchb3BU0Y7X8T/xHj
#M oQjZwcLsAd+ANuxgQkMpnzXwVt2ISNaEUnotGlDhfh1/gdlqIJQe2K6MFevIa/4VN0ISKiiipSo0CIMeqHgAZchUdwH+ahYHCkaMeb+A9swUmk
#M Rk4d5uBe/BZXoxFBJnP+q6ANm7ARrehENLoUcQnW4CFcgXoEtSmigsN4H8/jTexH2WnRKBNijPqpgPm4Dw/jSjQg+PlSnML7+C9sxiGUjYyAel
#M yJh3E/LkZRJjM6VNCGTdiIVnQiGj0CGnENHsM9mI06tauKDnyOl/AKvkInUqNUiDHqpxymYSX+iJswDsHPF9GDb/AinsPn6ERq+AU04Qb8Aatw
#M IfIymdGhgkN4FU/gA5QQjR4JxuMW/DcsxxQkalNED3ajGf9AK9pRMYqFGKN+CpiIX+F/4DZMQDA4KjiCd/EU3sZhVAy/gHFYhj9hJaYiJ5MZHa
#M o4grfwZ2zBMVSdfwICgtMCcqjDJNyCP+IWTEBQmyo4ivfwNN7BQfQiGsVCjFE/BYzHbfjvWI6JSAyOFCV8gqfwEvagz/ALGI9b8EeswFQkMpnR
#M IcUpbMVfsQn7UFa7gjMF1KEBReSQxzhMxTQswd24Co0Iak9EN3bgeTyHL9CJ1CgXYoz6KaAJ1+MPWIXpyBscEd34Ak/hOexEr+GXYApuxx9wOy
#M YjkcmMDhHd+Ap/x7P4Bj1qS0CCBDkEBN/LYxLmYQYaUMQFmIcLMR3zcQHq1KYKjqIFT+EtfIeyMSDEGPVTQBGXYR3W4VLUGxwRvfgSf8ez+AY9
#M iIZXHWbj13gESzEOiUxmdIjoxU48g7/hS/QgGlkBCfKoQz0mYBwKCL5XwCwsxWUYjwLGYwqaUEQ98ghqT4pOfI2X8Dy+QCdSY0CIMRqAOszGvX
#M gMV6MRweDoxW68jGewDSdRNXwC6rEID2ANLkU9gkxm9OjFTjyDp/AlehANveC0gIDE9xKMwzRMwxRchAvRiMRpAXlMw6WYg0YkyCGPHILTgtoT
#M 0YMD2IIX0ILvUDZGhBijAchjJn6Nx7EUTQgGRxXt2IqX8SZ2oYSq4REwHtfiYdyN2SjIZEaXXnyLZ/EUvkA3osEXkCCHxGkBBTSggAQBdZiOxV
#M iEGbgAk1GP4HsJ6jEeTcj7XlC7IlKUcRgfYBPexW50IzVGhBijAchjJlbhcVyHJgSDI6IP36EVr2ILdqOEqqGXwzTcikdwG6YhL5MZXfqwBy/h
#M r9iGDkSDK6CA8ZiEeiTIYTymYyLqEJDHdFyJSzEFDSggQfBDATkEBLUtoopedKMDX+MVvI5dKKFqDAkxRgOQx0yswuO4Dk0IBk9EL9rQis1owW
#M 6UUDV0AgqYh7uxHkswHolMZnSp4DDexP/BFrSjauCC0wICAhJMxEJchQtRhzwmYiamoA4BCRoxFZNRRIKA4PwVUcVJ7MdeHMY3eBfbcRJVY0yI
#M MRqAPGZiFR7HdWhCMLhS9KINW9GMFuxCCVVDI2AcrsI6rMZ8FBFkMqNLilP4EE/iVRxEWf8lSJBDHkXUIYc8puFGLMd8FJGgHuPRgJzvJcgjh8
#M TPExGdu4BgcEVUcBLfoAUfoQ1HcRAnUEE0xoQYowHIYzruxO9xAyYgGHwpevAdPsJmbMEulJAiGlw5TMWteBS/xDTkZDKjT0QXPsFf8A/sQ5+z
#M C76XoB4TMR4TcAEmooA8JmMxbsBsFJyWIIfEmYKBi4iooIwyUkT/WoI6FFCH4OeLqOAkvsbbeAPbcRJ9KKOKaAwKMUYDkMNU3IpH8UtMQ87QSN
#M GL79CKZryHPehAGdHgyWMG7sTvcCPGI8hkRp+IbmzDk3gRe1H20wLyyCFBQB2mYxHmYjpm4QIUkaAeUzEd45AgGFwRKaqoogfHcQTH0IPUTwso
#M Yipm4QIUkRi4FGWcxNd4B2/gMxxFGRHRGBZijAYgYByW4EHci/koGDoRPWjDx9iCj/ANjqIXqcFRh1m4B4/hWjQiyGRGn4hubMff8Sr2o+zHBd
#M RhIiahAQmKmIvrcSmmYBKakEdAQB55JAh+vuh7VfShhJPoxDHsxNfYjw6kflqCJszHjbgaM1GPRP9EpOjGUexAC97CdrSjD1FGiDEagIAiLsUD
#M WIfLUUQwdFL04gh24BO04BO0oRtVRAMXUI/LsBYP4HIUEWQyo1Mv9uBdtOIoKn5cggZMx2xMQA55TMXFuBD1yCNB8L3g54uoooIKUqToxhHswW
#M 4cxRHswh4cQy9SPy2gHrNwI1bgesxEAYlzk6KCDuzH52jFh/gKx1FGlPl/QozRABWxEGuwHotQj2BopSijhANoxdv4GHtwChUDl8MULMMjWI7p
#M yMtkRq8qOtCGw+hB6scFFDABk1GPBAEFNKCABMHgiYioohen0I5j6EYZp7AHX2M3jqMTJ1FCGamzy6EJF+Nm3ImlmIEiEj8uIqKCXrRjJz7Bh9
#M iO/TiFCqLM/xdijAaoiAVYi/VYhHoEQy8iRRcOYBvexlvYiS5EA1PAfKzGeixGE4JMZvSKSFFGBal/LSCPHBIEpwUEBIMnIkUFvejAIezE19iN
#M UyijC+04gpPoQxVVpIjOXQ5NmI9bsALXYibqEZypgi4cx2F8hQ+wDbvRjm6kiDI/EGKMBqiIBViL9ViEegTDIyJFNw7gbTyF93ESqf4LaMRiPI
#M LVmIeCTGZsiPonGHwRERFV9KELx3EEB/AVPsdOHEY3qkhRRhlVREQDl8M4XIybcQeuwQWo80MpStiLL/EtvsR2tKETFaQyPyrEGA1QEQuwFuux
#M CPUIhl5EihR9aMObeBIf4BRS/ZdgIm7CY1iB6cjLZDJDKSKiijL60IsOHMFB7MU+7MMeHMQJ9CJ1WnRaNHhyGId5uAE3YhaKCL5XwTFsxzbsxR
#M GcQA9SRJmfFGKMBqiIBViL9ViEegRDK6KMTpRwEjvxOjbjW3Qj6r88ZmIFHsGNmIxEJpMZbBEpqqiiD6dwBEdwHN9hN/bhENpxEiX0oIJo6OXQ
#M hJmYiymoQ3BaRIoSDuAATqEPVUSZswoxRgNUxAKsxXosQj2CoVXBcezEThzADnyMnTiJqv4LKGIB7sM6/AKNCDKZzGCIiKiiD904yf9lD0785C
#M DLBAE/X1V3V3WaQLiEjpCWhCOCBkwPRxAUCAQ0CFGCxtE4s8e/NRvnhwdC0CAEgcGgXEFHkEMkYCIhHAmEDjk6fVe9uyu7zrKiI5Curup6n8dR
#M HMRreBl/xDs4iBEcxhim0EATTa1VQQ119KGg+A+BGUxgAg2E9HcrEeEjqmEZ1mE9lqOOYnZN4lU8jEfwR+zHCEbRQPjwCgbwGdyCG3EW+lCklD
#M 6sQCAQaGIGEziMd7AXr2M/RrAHr+ItHMU0ZtBAIBDmTkFB8cECgZA+tBIRPqIalmEd1mM56ihmT2ASL+EnuBe7MIYZBMJHU8WJuBS34hqcjl4p
#M pQ+jiQZmMIkpTGMC7+ItvI7deA17cQBHcRijmETDe0LqCiUifEQ1LMM6rMdy1FHMnsAEdmAz7sYuTCJ8PD0YxGpswMVYhIqU0n8mvKeJCRzCAe
#M zHCEZxGG/gNezFfhzEUUxhBg00EVLXKRHhI6phGdZhPZajjmL2BCawA5uxBbsw6ePrxRJ8CRtwIQZQpJQ+SKCJGcygiWnsxw68hN14E0cwhoM4
#M iDFMYQZNBELqaiUifEQ1LMM6rMdy1FHMnsAEdmAztmAXJn18fRjCjfgGPot+FCml/1eggSkcwQG8iwlM4nU8jRfwJg5hEg00MIOm94SU/o8SET
#M 6iGpbiJqzH+ehHMXsC43gRm3E3/ohJH09BHefiZnwN56GGIqXuFd6vgUkcwdvYhZfxOo5gCu/iVezDGGbQ9J6Q0l9RIsJH1IcluAG34CIcj4rZ
#M 08QonsVm3Ic9mPLxVLAQn8MGrMEZ6JVSd2piBg00EWhiFG/hVbyI57EL72ACDcxgHJNoIqT0dygR4SPqwSm4BDfiSpyJflQce4EZ7Mfj2IzH8D
#M ZmfDwVnIgr8R1ciZNQkVL3aWAMIxjBBJqYxjv4A3ZgJ17HQUyi6T2BQEjpQygR4SMq6MeZuAzX4R+wGP2oojh2GjiCHXgA9+FFHEXTx1PBybgK
#M /4zLcQKKlLpLYAKv42m8gAOYwTQO4nXsw0GMYwYhpY+pRISPoYIFOBOX4CpciEEchz70oKD4aAINjOIVPIYH8DTewbSPr4ITcSU24gs4CRUpdZ
#M dp7Mdv8CB+g3cwgyamMIYJNNCU0jFSIsLHVMECfBIrsBLn4ZM4GSdiAL0oKD5YeE94T6CJaRzFHvwKP8dT2IcphI+vguOwEt/A9TgDvVLqHoGj
#M eBFb8QBexlE0EQgEmlI6xkpEOAYq6MdJOBNn4UwM4WwM4RTUUUXxl5qYxjSaaGAMI3gTL+JJPIN9mEA4NgrqOAfr8DWchxqKlLpDEwfxBL6PX+
#M IdzCCkNMtKRDhGKuhBPxZiEU7DOfgszsHpWICK92tiEofwLsYxjYPYgz3Yg1exH5NoOrb6MIQb8Q18Fv0oUuoOTYzgYXwXT+AwQkotUCLCMVRQ
#M UEEv6jgZS7AMS3A8qt6viTHsw16MYhpjOICDOIpxzKDp2OvDEqzFBqxAP4qUukMDI9iGTXgSRxBSaoESEWZJQUEv+rEIJ6KOguI9gcAUDuMwJt
#M BEEzNooIlAmB19WIK12IAV6EeRUndoYATbsAnbMYqQUguUiDDLCgqq6EFB8ZeaaKCBpv8QWqMPS7AWG7AC/ShS6g4NjGAbNmE7RhFSaoESEVqo
#M +NvC3OnDEqzFBqxAP4qUukMDI9iGTdiOUYSUWqBEhPQnfViCtdiAFehHkVJ3aGAE27AJ2zGKkFILlIiQ/qQPS7AWG7AC/ShS6g4NjGAbNmE7Rh
#M FSaoESEdKf9GEJ1mIDVqAfRUrdoYERbMMmbMcoQkotUCJC+pMazsKN+DouQD+KlLpDAyPYhk3YjlGElFqgRISkYAHOx9dwE5ahJqXu0cAItmET
#M tmMUIaUWKBEhqeAEXIZv4Rqcih4pdY8GRrANm/AkjiCk1AIlIiRVnIpr8B1chuNRpNQ9mhjBL/BdPIFDCCm1QIkIXa6gD0P4Mr6BFehHkVL3aO
#M IQnsQPsA1vY0ZKLVAiQper4ASsxC24HmegT0rdJTCGF/Fj/BQ7MSmlFigRocv14gxci1sxjEWoSKn7TGI37sEdeAHjCCnNshIRulhBHcvxVdyM
#M c1BHkVL3mcIebMXteA7jCCnNshIRuljBQnwO38D1OAN9UupOU9iDrbgdz2EcIaVZViJCF6viVFyBr+NKnIIeKXWnKezBVtyO5zCOkNIsKxGhi/
#M XhTNyAW3ERFqIipe40hT3YitvxHMYRUpplJSJ0sRqW4iasx/noR5FSd5rCHmzF7XgO4wgpzbISEbpYDcuwDuuxHHUUKXWnKezBVtyO5zCOkNIs
#M KxGhi9WwDOuwHstRR5FSd5rCq7gXP8LzGEdIaZaViNDFaliGdViP5aijSKn7BCawE3fjLryECYSUZlmJCF2shmVYh/VYjjqKlLpP4AiewY9wP1
#M 7DtJRaoESELlbD2bgZ67EcdRQpdZ8m3sVjuA2P4AAaUmqBEhG6VEEN52IdvobzUEORUvdpYgQPYxO24zBCSi1QIkKXqmAAK3AL1uJT6JNSd2pg
#M BNuwCdsxipBSC5SI0KWqOBlXYAOuxKmoSqk7NTCCbdiE7RhFSKkFSkToUj04Ddfh27gYC1Gk1J0aGME2bMJ2jCKk1AIlInSpHizG9fg2VmIARU
#M rdqYERbMMmbMcoQkotUCJCl+rDmViLDbgQ/ShS6k4N7MdD+C5+jVGElFqgRIQuVFDHcqzHzTgbNSl1rynswVbcjucwjpBSC5SI0IUKjsMl+A6u
#M xWmoSqk7BcbxPG7HVryKKSm1SIkIXaiCk/BF/Bd8HiegSKk7BUbxa/wrHsLbaEipRUpE6EK9OANfwj/iIixAkVJ3CoxiOzZhG0bQkFKLlIjQZQ
#M rqOB+34iYsRU1K3Sswiu3YhG0YQUNKLVIiQpcpWICV+BZuwGL0Sql7BUaxHZuwDSNoSKlFSkToMgUDGMa3cT0G0SOl7hUYxXZswjaMoCGlFikR
#M ocsUDGAYG7EGg+iRUvcKjGI7NmEbRtCQUouUiNBlCgYwjI1Yg0H0SKl7BUaxHZuwDSNoSKlFSkToMgUDGMZGrMEgeqTUvQKj2I5N2IYRNKTUIi
#M UidJmCAQxjI9ZgED1S6l6BUWzHJmzDCBpSapESEbpMwQCG8W1cj0H0SKl7BQ5jOzbhYYygKaUWKRGhyxQswEp8CzdgMXql1L0aOIBf4jY8jnfR
#M lFKLlIjQZQrqOB+34machZqUutcUXsPPcAeewShCSi1SIkIX6sWZ+DK+iQuxAEVK3ScwgR24C3djJyYRUmqREhG6UAUn42r8V6zCQhQpdZ/AOJ
#M 7Hj3AvXsWUlFqoRIQuVHACvoD/ji/geBQpdZ/AOJ7D7diKPZiSUguViNCFChbi8/hvuAonoiKl7hMYw7O4HffhNUxJqYVKROhCBQvwOXwbN2Ax
#M eqXUfZo4gqdxOx7EG5iWUguViNClaliKm3ALzscCFCl1lwb24zH8CI9hPxpSaqESEbpUDz6BL+BWrMIp6EGRUveYwmu4H3fiGRxBU0otVCJCl6
#M rgOHwaa3AtluNE9KBIaf4LTGEnfoq78CLGEVJqoRIRulRBD07CBbgaX8RyLEIPipTmt8AYduDHuBu7MCGlFisRoYsV9OIkXICrcRXOwyL0SGl+
#M a+IQfoM78BDewLSUWqxEhC5X0IuT8VmsxtU4FwtRkdL81cB+/AI/wBN4F00ptViJCElBHz6BS7AOX8AgeqU0f81gHx7E9/AbjCKk1GIlIqQ/KR
#M jABfgabsRS1FCkND9N403cj+/jaYwhpNRiJSKkP6thKW7E1/AZDKBIaX6axCu4G3fi95hASKnFSkRIf9aD03AVvoFVOBFVKc0/gTE8ix/iPryG
#M aSnNgRIR0p9VcDwuxj/iWpyOHinNP4Ej2I7/gW04gKaU5kCJCOnPCvrxGdyKr+As9Elp/mniEH6Jf8GjOIyQ0hwoESG9Tx+WYC02YAX6UaQ0v0
#M xjHx7EbXgKRxFSmgMlIqT3qeIkXI1/xuU4HkVK80cTR/ECtuAe7MKklOZIiQjpfQoW4lL8E1bjVFSlND8EprEPj+AubMc7aEhpjpSIkN6noI7z
#M cQu+gmWoo0ip8zVwGC/gXtyPnRhDSGmOlIiQ/kIvBnENbsGlOAlVqZMFmmii6YMVVFBBxfwTGMdubMNWPI0DmJHSHCoRIf2FChZiBb6KL+Es9K
#M FInSbQwBSO4gim0PR+BT0YwAnoR8X8MoN38AR+gsewF1MIKc2hEhHSXyjow6fwJdyCFTgOFakTBAJNTOMI9mEPXsdhNLxfBQMYwgVYjBqK+WMC
#M u3A3tuBFjKEppTlWIkL6QD04BVfg67gCp6JHakfhPYEGZjCFoxjBK/g9XsIeHEHD+1VwAi7EGqzESaiaHwJjeBo/wP14A9NSagMlIqQPVMFx+C
#M y+hhtwFuooUrtoYgZNNDGJURzEfuzFbryEndiLg5hCeL+C4/Bp3IgbsBT9KDpf4DCexL9iG95BQ0ptoESE9IEK+rAEq3EjVuIU9KBIcyH8hyaO
#M 4gCOYBKH8AZewx68jn3Yj0OYwAzCB+vDJ3EVvopLcBJ6dL4Z7Mcj+D6ewLtoSqkNlIiQ/qoqjsencQ2uwwVYhKrUKuE9DUxjBk1M4U08jz04gn
#M fxOvZhBIcxgWk0EAh/XQXH4zP4Cq7H2ehHRedqYhQv437cg9/jKEJKbaBEhPRXFfTgJHwWX8JqLMMCVKSPqokmmgh/W2AGR7APBzCBCezBb7AT
#M oxjHEYxhGg0Ewt+noBenYxW+gs9jMXpRdKZpvIVHsQVP4C3MIKTUBkpESH9TQR8GcTnW4jIMoo4ifVhNTOAgjmIG4a8LjGMPnscuHMEUDuINHM
#M A0GmiiifDRFCzAEFZjHT6HE1DRmaawG1txF57DUTSl1CZKREj/qQoWYCmuwLVYidNQQ5E+jCnsw+/wCkbR9Nc1MY7XsAOvYxxNzGAaMwiEY6OK
#M E/A53IJrsQR9KDrPJHbhbmzGi5hASKlNlIiQ/i5VLMRZuALX4iJ8An2oSH+PwDhexH3YjnfQ8NcFpnEEB3EUTYT3hGOvoIYhXIebcREWoUfnmc
#M QubMFm7MAEQkptokSE9HerYiGW4gpcgwtxGmqoSP+ZwBiexg/xEPZhxt8WaKCBptaoYhEuwpdxFc7GcajoLJPYhS3YjB2YQEipTZSIkD6UKhZi
#M KS7HNfgcTkcNRfpbAkfxFL6HB7APM/620HoFffgkLsF1uBJLUNNZJrELW7AZOzCBkFKbKBEhfWhVLMRSXI7VWIlPoIYi/TWBo3gKt+FB7MWM9l
#M TBAizBVfgGVmIAReeYxC5swWbswARCSm2iRIT0kVSxEEtxBa7BRfgEaqhIHyRwFE/hNjyIvZjRvqpYhMvxT/giTkJF55jELmzBZuzABEJKbaJE
#M hPSRVbEQS/F5XI2LcDpqqEj/v8BRPIXb8CD2Ykb7KliAC/GP+DLOQK/OMYld2ILN2IEJhJTaRIkI6WOpYiHOwuW4BhfhNNRRQZH+r8BRPIXv4Q
#M HsxYz2VsNS3IRbcT7qKDrDJHZhCzZjByYQUmoTJSKkj62KhTgLl+IKXIBP4gT0okj/W2AMT+P7uB9vYlp768Vi3IBvYSUWoOgMk9iFLdiMHZhA
#M SKlNlIiQjokqjsMncQFW4hKch5NQQ0UKTOAF3IGfYjcmtbceDOJ6fBvDGEDRGSaxC1uwGTswgZBSmygRIR0zVdRwEs7GKqzCeTgNA6ii6G5T2I
#M P78CM8izGE9tWDQazBRgxjAEVnmMQu/BSb8XtMIKTUJkpESMdUQS9OwFJ8DsO4EENYiF5UUFB0nyYO4FHchkdxAE3tqweDWIONGMYAis4whd3Y
#M is14DkcRUmoTJSKkY66giuMwiPMwjAtxFk7GcehHFUV3CYzhWfwI92EPprSvHgxiDTZiGAMoOsMM9uFh3IEn8S4aUmoTJSKkWVFQQQ2LcAbOxf
#M k4B+diCRaiqvtMYTe24k78DqMI7akHg1iDjRjGAIrO0MQh/Bo/ws+xF9NSahMlIqRZVVBFHYuwGOfhCnwen0I/KrpLA+/gcWzGY3gL0wjtpweD
#M WIONGMYAis4QGMOz+BHuwx5MSalNlIiQWqKgin6cjstwAy7BYtRR0T0CY9iJB7AVz+MQmtpPDwaxBhsxjAEUnSEwgR24C3djJyYRUmoDJSKklq
#M pgAYZwOVZjGIPoR0X3mMEB/Bp34mHsw7T204NBrMFGDGMAReeYwh78DHfiGYwipNQGSkRILVfFAIZwGa7BP2Ax6qjoDoExPI87sRW7MYXQXnow
#M iDXYiGEMoOgcDTyF8GEAACAASURBVIzgEdyGx/EumlJqAyUipDlRxQCGcBlW42IMooaK7jCJP+Je/BgvYBShvfRgEGuwEcMYQNE5AoexHZvwME
#M bQlFIbKBEhzZkqBrAEq3AdhnE66qiY/xp4B0/gTjyCtzCjvfRgEGuwEcMYQNE5AqP4Fb6Ln2M/GlJqAyUipDlVxQIMYRVWYyUWox8V81tgHC/j
#M HmzBSxhDaB89GMQabMQwBlB0jsAYnsUPcR9ew7SU2kCJCGnOVbEAQ1iFa3AxFqOOYn6bwX48hjvwOPZjRvvowem4Ft/GxViIorNM4hXcgzvxAs
#M YRUppjJSKktlDFAIawCmtwCU5DL4r5K3AUO7AF9+APmEBoD1WcgivxTVyBk1HVWRrYj1/gB9iOA2hKaY6ViJDaRhUDWIrVuBErcAKq5rcpvImf
#M YzN+g3fR0B4qWIgLsR5fwhL06SxNHMEz2IwHsAdTCCnNoRIRUlvpwSJchBtxFc7CAKrmrwYO4RlsxUPYhTGEuVdQx7n4Kr6Kc1FD0TkCU3gVD+
#M In+C0OoSmlOVQiQmorBX0YxCW4FpfhU1iAqvkpMIW92I4teBxvYUZ7qGEZbsZ6fBp1FJ2lgXfx79iMn+NNTEtpDpWIkNpOBXUsxjBWYxWWYABV
#M 81MTY/gDfooteAkTCHOvD2dhLW7FZzCAorMExvA7bMa9eAWTUppDJSKktlRBHadjGNdiFYYwgKr5aQZvYxu+hydxGGHu9eJ0XI1bcSlOQlVnCU
#M xgBzbjbuzEpJTmUIkIqW1VUMMgLsZqXIYhDKBq/gkcwVP4Ph7EXsyYexUcjwuxDtfjLNRQdJYJ/AFb8BO8hHGElOZIiQiprVVQx2IMYzUuwxAG
#M UDX/TGIntuAu7MAEwtwq6MWZuA63YiWOR0VnmcLreBB34WkcRFNKc6REhNT2KqhjMVZiNVZhCAOoml+m8Sbux/fxWxxFmHsVLMJl+CauwSfQo7
#M M0cBBP4cf4N7yOKSnNkRIRUkeooI5BDGM1VmEIA6iaP2bwFh7C9/FrHEaYewX9WI5bcDPORk1nCUxhN36GO/AcxhBSmgMlIqSOUUEdizGM1bgM
#M QxhA1fzQwAE8gR/iEezHjPbQi8W4Ht/ESixE0VmaOIBHcRsexQE0pTQHSkRIHaWCOhZjGNdgFYYwgKrOFxjF87gLW7Ebk9pDBSfiUnwTV+E09O
#M osgTE8h9txH/ZgSkpzoESE1HEqqON0DONarMIQBlDV2QKT+AO24C68hEmEuVfQj3NwI27CpzGAis4yhd3YijvxPI4ipNRiJSKkjlRBDYO4GKtx
#M GYYwgKrONomduBubsQMTCO2hB5/AFViPK3AqenSWBvbjUdyOx/EOGlJqsRIRUseqoI7FGMY1WIUhDKCqc01iF7ZgM3ZgAqE9VHAcLsSt+BKWoE
#M 9naWIUz2Mz7sNuTEmpxUpESB2tgjoWYyVWYxWGMICqzjSJXbgbm/EiJhDaQ0E/Po1bcROWoqazBCaxEz/FXdiBcYSUWqhEhNTxKqhjEMNYjVUY
#M wgCqOs8kduNebMbvcBShPRTUsRzrsQ7LUNN5pvEaHsSdeBqH0ZRSC5WIkOaFCupYjGGsxmUYwgCqOss09uKXuBu/wn5MIcy9gjqWYz3WYRlqOk
#M 8DB/Ak7sAv8BampdRCJSKkeaOCOhZjGNdgFYYwgKrO0cQRvIyH8RCexwhmEOZWQR3LsR7rsAw1nScwht9jC7ZiJ8YQUmqREhHSvFJBHadjGNdi
#M FYYwgKrOMYOD2IGH8RB+h0NomFsFdSzHeqzDMtR0pmm8gUfwUzyJtzEtpRYpESHNOxXUMIiLcR0uxxD6UXSGwAwO4Bncg3/Dq5g0twrqWI71WI
#M dlqOlMTYziD3gQ9+AFjKIppRYoESHNSxXUcSauxE24FCejqnMEJvAKtmIzXsAYwtwpqGM51mMdlqGmc81gBL/CZvwC+zAtpRYoESHNWxWcgGF8
#M Hdfhk+jVWaaxF9twJ36Nd9EwdwrqWI71WIdlqOlcgXHswN3YgpcxiZDSLCsRIc1bBQvwWXwdN2IIfTpLA4fwLO7BQ9iFcYS5UVDHcqzHOixDTW
#M ebwqu4F3fgeYwhpDTLSkRI81ZBDediHdbhPPSj6ByBKbyJR3EXnsQIGuZGQR3LsR7rsAw1nW0ab+BB3I6ncQRNKc2yEhHSvNaLQVyHDfgHHI+K
#M ztLEKJ7FnfgZ9mDK3CioYznWYx2WoaazNbAfj+EOPIb9mJHSLCsRIc1rFSzCFfgOvogTUdV5JvEq7sEd+B3GEVqvoI7lWI91WIaaztbEKJ7DXf
#M gZdmMKIaVZVCJCmtcKjsOl2IircRp6UXSWBt7Bz/FdPIlRhNYrqGM51mMdlqGmswWm8Aruw4/xPEbRlNIsKhEhzWsF/TgfN+JqnIOT0IeicwQO
#M 4VH8Cx7BQYTWK6hjOdZjHZahpvM18A4exQ/xGEbQkNIsKhEhzXu9OBWfwaVYhc/gVNRQdIbAKP4d/4qH8DZmtF5BHcuxHuuwDDWdL3AE/47v4S
#M Hsw4yUZlGJCGneK+jDIizFKlyNi3Aq+lC0v8AEduDH+Cn+gAmE1iqoYznWYx2WoabzBY7iKdyGB7EXM1KaRSUipK5Q0IOFOBtX4lqswCnoRdH+
#M pvEmtuHHeAojmEZonYI6Po1bsA7LUNP5AkfxFL6HB7AXM1KaRSUipK5RUMXxOAdX4zp8FieiR/tr4DCexwP4OV7CETS0TkE/zsd63ISlqOl8gT
#M E8je/jfryJaSnNohIRUlcpqGIRLsANuA7nYgAV7S0whbfxa9yDR/AGphFao4KFWIlbcT3OQJ/OF5jAi7gL92InxhFSmiUlIqSuU9CL03AZvozL
#M cQbqqGhvTYxjJ+7HVryAw5jRGj04FV/AN3A5TkHV/DCNvXgEW7Adb2NGSrOkRITUlSroxxJcjutwMQZRR9HeZnAAz+AB/BK7MIoGwuzqxRm4Hh
#M vwOSxEMT80cRQv4V5swcuYQEhpFpSIkLpWFQswhM/jBlyMT6BXewtM4y38Fg/hcbyCI2ggzJ4+nIm12IAVWIBi/pjG67gfP8BvMYaQ0iwoESF1
#M tSqOwzm4HmtxAY5DRXsLTGIfnsHD+BV24xCm0DQ7+rAEa7EBK9CPYv6YwV48gO/hKRxFSGkWlIiQul4PTsUq3IIv4DT0an9NTOJtPI8n8Vu8jH
#M 0YR8Ox14clWIsNWIF+FPPHDPbh33AbfoNRhJRmQYkIqesVDOAC3Iy1OBv9KNpfE1N4F7vxLJ7Ab/AaxtB0bPVhCdZiA1agH8X80cB+/AI/wBN4
#M F00pzYISEVL6X/pwBq7CV3AxTkUv/id78OKdd10nCPj5vnlza0JaqEALUuReBKtSEOowKb1YRyqCY4GqdHc4K//V7HF2wkiFAkGmCAGrAgoqQS
#M ijRG0caYVUsZRL09ze5LNzjnvOLLvOjJf8fu/bns/zFJ0v0MJJvI4XcADP4whmEJZPD9ZhJ3ZjA/pRnD6W8A5ewP14Cq9jQUoVKBEhpX/TwBAu
#M xxZsx9U4C90oTg2LmMGv8QM8gefwBhYQlkcP1mEndmMD+lGcPgIn8SoexiM4hDkpVaBEhJT+TUEXVmE9bsJN+DBWoxvFqWEJJ/EaDuAR/BhvY8
#M ny6ME67MRubEA/itNHYA6HMIoH8TPMIqS0zEpESOn/KGhiFdZjGJtxFT6AbhSnhkW8g5fwEJ7EYcwh/OV6sA47sRsb0I/i9DKHSYxiHyYwi5DS
#M MisRIaX/S0ETq3A5hrEFV2M1ulF0vsA8XsMBPIoXcQwthL9MD9ZhJ3ZjA/pRnF7mMIlvYB9+ilmElJZZiQgp/T8KmliJK3ATtuAqnIVuFJ1vEe
#M /iVXwL38JPcByL/jI9WIed2I0N6EdxepnHr/AYHsArOIGQ0jIrESGlP6CgiVVYj824CVfjLDRRdLZAC8fxEzyBx/ELzCD8+XqwDjuxGxvQj+L0
#M 0sJRfBv34wd4C4tSWmYlIqT0HyhoYhXWYyt24MMYQkPnCyzgTXwfD+AZ/A4tf74erMNO7MYG9KM4vSzhHfwIe/EtTGFBSsusRISU/hMFTZyFa/
#M A5bME69KHofIEZTOBhjOIQZv35erAOO7EbG9CP4vQSmMbL2IvHcAQLUlpmJSKk9F8o6MEHMYyd2Ihz0YuGzreAI3gM9+Egpv1e+NP1YB12Yjc2
#M oB/F6SUwg4O4D/txBPNSWmYlIqT0R2hgABfjRmzDx7AGvWjobC0cxbewFy9hGi20sIhA+OP0YB12Yjc2oB/F6SUwg4PYi/04jHkpLbMSEVL6I3
#M VhEBfjk9iCa7AGvWjoXIt4C+P4Fn6Bd/EO3sQ7mEULgfCf68E67MRubEA/itNLYAYHsRf7cRjzUlpmJSKk9Cfowhm4CJ/ENnwc56AbBQ0UFJ0j
#M MIPf4Fc4hvfwBn6OQ3gDxzGDFpb8x3qwDjuxGxvQj+L0EpjBQezFfhzGvJSWWYkIKf2JunAGLsInsRlXYAg96MMK9KChcyxhHrNYwDzewq/wU0
#M zg5ziCY5jFkj+sB+uwE7uxAf0oTi+BGRzEXuzHYcxLaZmViJDSn6ELg/gQPoorsBqDWIuLcC760NA5AuH3lrCA93AUv8JP8CIO4g3MYAnh3xV0
#M Yx12Yjc2oB/F6SUwg4O4D/txBPNSWmYlIqT0Z+rCCqzGagxgCJfir3At1qIHRWcKLGEO7+INvIzv4AW8gTmE9+vGBfgM7sDV6EdxeglM4yXsxT
#M dxBAtSWmYlIqT0F2igC010oQ8XYAtuxUdxBho6W2ARM3gDL+AZ/BTvYtH7dWMNhnEzLkMfitPLEo7jeXwd38ZRtKS0zEpESGkZFL/XhVW4Hrux
#M Beei6dSwhBlM4aeYxDtY8n4NrMLl+AjWoNvpZwGv4yk8gBfwNpaktMxKREhpGRX0Yz2+gFtxCXpRnBqWMId38A7msOT9CnowhDPRh4bTzxz+FY
#M 9iH36CkwgpLbMSEVJaZt04DzvwJVyDM1CcOgKLWET4wwoa6ELD6Scwj0N4BPswgVmElJZZiQgpLbMGzsQN+CK24Bw0nZrCH1ac3gIz+Bkexih+
#M gVkpVaBEhJSWWUE/1uM23IrL0IcinSqW8C5+jAfwBH6NeSlVoESElCrQjfOxHXdgI1ahIZ0qFvEmnsZ9+B7ewqKUKlAiQkoV6MKZuBafx1Z8EL
#M 0o0qmghaN4EvfiBbyHkFIFSkRIqQIFfbgI27ETH8dZ6JJOBS1MYQwjGMc0QkoVKBEhpYp0YSWuxs3YiUvRiyJ1uham8ATuxTimEVKqQIkIKVWk
#M oIk12IY9uA6DKFInC8zhCJ7AXryEkwgpVaBEhJQq1MBKDON/4K+xEkXqZAv4HV7BGJ7AIcwhpFSBEhFSqlDBIK7H3diKs9EldaolvIefYAzfxq
#M s4jpaUKlIiQkoVKujDVdiFz+Ji9KFInWgBR/FtPIQf4hgWEFKqSIkIKVWsG+fhJtyGT+BsNFGkTjOHSXwDD+FVTCOkVKESEVKqWAODuByfxs34
#M MIbQkDpJYBav4kE8gknMIaRUoRIRUqpBE6txA27HZqxB06kh/HGKU9sSTuAl7MM3cRjzUqpYiQgp1aBgAB/FnbgZF6BH51vCAuaxiPD/a6AbPe
#M hCcWpaxO/wPdyPp/EmWlKqWIkIKdWgoA8fxhdwCy5BH4rOtYRZHMWv8Q4WvV9BH87BBViFplPTAl7Hk9iLcbyHJSlVrESElGrSgwuxHbfg41iN
#M JorOtICj+AGexWHMe78GzsTHsAWXox/FqSUwh1/hMTyAV3ASIaWKlYiQUk26sBIfxjZsxZVYhSaKzrKEafwEj2AMh7GA8HsFDazGJnwBN2A1mk
#M 4tiziOg3gc38QhzCGkVLESEVKqSUETZ+EqbMFmrMeZaOocgXm8gaexDz/AcSx6vwYGcRVuxg5cgUE0nBoCc5jEkxjDS3gTLSnVoESElGpU0I2z
#M cDW2YzsuxwAaOsMijuFFPIpv4TXMIbxfQTfOxifwOWzG+ehG0fkCJzCOvTiAX2MWIaUalIiQUs0KunEObsTtuBGr0aX9AnP4JR7HIziId7HkDy
#M vox0W4GZ/HRzCAovMt4hiexj/he3gLi1KqSYkIKbVBwRm4DndhO9agqb0Ci3gbP8YonsRhzCP8x7rwAWzGXfgrrEJD55vHYTyGB/AyTiCkVJMS
#M EVJqg4IBbMQe7MBaNLVXC+/hEL6Dx/Ey3sai/1zBED6Jv8MWrEZDZwvM4FXsw6OYxBxCSjUpESGlNigYwEbswQ6sRVP7LOEEJvE0nsJLeBPzCP
#M +5gjNwA+7GVqxGl862hHcxjvsxhtexIKUalYiQUhsUDGAj9mAH1qKpfebxOp7GP+OH+A3mEf5rBYPYhLuxFavRpbO18Bs8jfvxfRzDopRqVCJC
#M Sm1QMICN2IMdWIum9ghM46cYxX5M4iTCH6dgEJtwN7ZiNbp0rsAcfonH8BD+BScQUqpRiQgptUHBADZiD3ZgLZraYxHH8BwewHdxFC1/vIJBbM
#M Ld2IrV6NK5lvAeXsaDeByvYR4hpRqViJBSGxQMYCP2YAfWoql+gXkcxhN4EC/hXSz54xUM4gbcja1YjS4UnWkRv8MzuA/P4hgWpVSzEhFSaoOC
#M AWzEHuzAWjTVbwnT+BeMYj8mMYfwxysYwHX4MoZxDvrQjYbO08JRPIl78QLeQ0ipZiUipNQGBQPYiD3YgbVoql8Lv8XTeBDfw5to+dMU9OEKbM
#M XHsQ4X4hz0oegsLUxhDCMYxzRCSjUrESGlNigYwEbswQ6sRVO9AnP4OR7BI5jASYQ/XROrcAHOx4exDdfgTHTpLC1MYQwjGMc0Qko1KxEhpTYo
#M GMBG7MEOrEVTvQIn8COM4En8Bi1/noIu9GAI1+BObMO5aOosLUxhDCMYxzRCSjUrESGlNigYwEbswQ6sRVO9lnAc38VX8SzeQfjLFAziGuzBDq
#M xFU2dpYQpjGME4phFSqlmJCCm1QcEANmIPdmAtmuoTWMARPI778BJOIvxlClbgGtyFv8FadOssLUxhDCMYxzRCSjUrESGlNigYwEbswQ6sRVN9
#M lvAOXsLDeByvYd5frqAfV+FO3IIPoUdnaWEKYxjBOKYRUqpZiQgptUHBADZiD3ZgLZrqs4DXcQD78CMcx6Ll0YML8VnciY+gH0XnaOENPIF78S
#M KmEVKqWYkIKbVBwQA2Yg92YC2a6jOLSTyChzCBkwjLowursQ134wYMougcCziMx3AfDuIkQko1KxEhpTYoGMBG7MEOrEVTPQKz+BkexCgOYQ5h
#M eRSsxGbcgxsxhKIzBGbxMzyIh3EIc1JqgxIRUmqDgkFci7uwA2vQVI/ALCawD6OYxJzlUzCEYdyDYQyh6AyBafwI/wtP4rdoSakNSkRIqQ0aWI
#M VN+DJuwjnoUo/ALCawD6OYxJzlUzCEv8ZXsBkrUXSGwDt4Bv8TT+NthJTaoESElNqgG2uxHXfgOqxCQz0Cs5jAPoxiEnOWT8EgbsDd2IbV6NIZ
#M FnEMB/BVPIcTCCm1QYkIKdWsoBeX4nP4PK7EChT1CMxiAvswiknMWT4F/fgIdmMnLkSPzjCP17Afe/EKZhBSaoMSEVKqWcEgrsYu7MSH0Ks+gV
#M lMYB9GMYk5y6sHF+EW3IGr0I+ivQIz+Bfcj0fxK8xLqU1KREipZl04CzfgDtyENWiqT2AWE9iHUUxizvJq4jx8Gl/GNRhE0V6LeAc/xH04gKNo
#M SalNSkRIqWY9+CA+hduxEUNoqE9gFhPYh1FMYs7y6sI5uAlfxiasQkP7LGEGh/EdjGIcb2NRSm1SIkJKNSpYgfX4PD6HS9GHoj6BWUxgH0YxiT
#M nLq4FVuA63YzvOQ7f2CMxjCs/jCXwfRzCLkFKblIiQUo0aWIkb8CVsxTloqldgFhPYh1FMYs7yKujHenwOt+Jy9KOo3xJO4GWM4in8K6axJKU2
#M KhEhpRp14Sxswd9hE1aiqFdgFhN4EKM4hDnLrxvnYzt24TqsQkP9lnAcz2AEz+AtLEqpzUpESKlGTZyLT+G/4VoMoqhXYA4/xygexs8wi7C8Gl
#M iF63AHtuE8dKvfEo7hAP4B38d7CCm1WYkIKdWkoBcX4xbswlXoQ1G/eRzG49iHl/Aeliyvgj5cgdtwKy5HP4p6LeIYDuCreA4nEFJqsxIRUqpJ
#M F1bhE9iFbTgP3dpjEcfwPXwNz+B3WLT8mliLbdiNT2AlGuq1iGM4gK/iOZxASKnNSkRIqSY9WIe/wS58DGegoT0C7+EF3IsncRQty6+BIVyHL2
#M I71qKpXos4hgP4Kp7DCYSU2qxEhJRqUNCPK7ELt+AS9KJoj8A0xjGCMUyhZfkV9OFyfB5/i8vQp16LeBNP4R/wQ5xASKnNSkRIqQYNDGEj7sAO
#M nI9u7ROYxjhGMIYptFSjG+fh07gL12AFivrM4zD2Yy8OYgYhpTYrESGlGjRxDjbjDnwSq9GlfQLTGMcIxjCFlmp04QPYhrtxPQZR1CNwEgdxP/
#M bjNcxLqQOUiJBSDXpwIT6D27EBZ6Bon8A0xjGCMUyhpRpdWI2tuBubMIiiHot4C8/ga3gGx7AopQ5QIkJKNejFxbgVu3Al+lG0T2Aa4xjBGKbQ
#M Uo0urMZW3I1NGERRj3kcxmN4AC/jBEJKHaBEhJQqVtCLy3Ab/hbr0YuifQLTGMcIxjCFlmp0YTW24m5swiCK6gVm8SoexDdwCHMIKXWAEhFSql
#M jBIK7GF7ATF6FXewWmMY4RjGEKLdXowmpsxd3YhEEU1QvM4BXsxX68hnkpdYgSEVKqWBfOwidxJzbjHDS1V2Aa4xjBGKbQUo0urMZW3I1NGERR
#M vcBJHMRe7McRzEupQ5SIkFLFmliL7fgSrsMZaGivwDTGMYIxTKGlGl04G9vwd7gegyiqFziBF/F1PI5fY0FKHaJEhJQq1ouLcAtux1XoR9FegW
#M mMYwRjmEJLNXrwQXwGX8THsAJF9RZxDN/H1/E0fouWlDpEiQgpVaigHx/FF3Ez1qFb+wWmMY4RjGEKLcuvYBBX4wvYiYvQqx4LOIIn8AB+jHex
#M JKUOUSJCShUqOAObcDe2YjUa2i8wjXGMYAxTaFl+TazBZtyOTViNLvWYwy/xKB7ATzGDkFKHKBEhpQoVDOGvcQ+GsRJF+wVO4AXcizEcRcvyKu
#M jDFbgVt+JyrEBRjzlMYhQP4lXMIqTUIUpESKlCBUMYxj0YxhCK9lvCcTyHr+E7+C0WLa8GVuE63IFtOA/d6jOHSYxiHyYwi5BShygRIaUKFQxh
#M GPdgGEMo2m8Bb+BbuB8/wttYsry6cT62Yxeuwyo01GcOkxjFPkxgFiGlDlEiQkoVKhjCMO7BMIZQtN8cDuEbeAiv4iTC8inoxxW4FZ/DFehHUZ
#M 85TGIU+zCBWYSUOkSJCClVqGAIw7gHwxhC0V6BGUxgH76BScwhLJ8GVuFa3IHtOA/d6jWHSYxiHyYwi5BShygRIaUKFQxhGPdgGEMo2msJJ/AS
#M HsDjOIx5y6sL5+AmfAmbcCYa6jWHSYxiHyYwi5BShygRIaUKFQxhGPdgGEMo2quF3+FZ3I9n8SZallcTa7ADd+FaDKKoT2AOkxjFg5jALEJKHa
#M JEhJQqVDCEYdyDYQyhaJ/APF7DN/EgXsYJLFleTazFDuzBRgygqE9gBhN4GI/gF5iVUgcpESGlChUMYRj3YBhDKNonMI1X8CD2418xj7C8mliL
#M HdiDjRhAUZ8lvIsX8QDGcAQLUuogJSKkVKGCIQzjHgxjCEX7LOItfA9fw9P4HRYtvybWYgf2YCMGUNSnhd/gO/g6nsNxLEqpg5SIkFKFCoYwjH
#M swjCEU7RGYx2F8E/fjZUwjLL8m1mIH9mAjBlDUIzCHQ3gUD+GnmEFIqYOUiJBShQqGcCO+gs1YhaI9lvAuXsSDeAJHMK8aTazBp3AXrsMginos
#M 4Th+iK/jAKbQklKHKREhpQoVDOIT+O/YjnPQpT0W8Gs8hQcwjrexpBpdOBs34UvYhLPQUI95HMY3cT9exgmElDpMiQgpVaigD1fidtyKi9Grfo
#M GTeBUP41EcwixCNRpYiY24A5/C+ehWvcAMfoL78Sh+hTkpdaASEVKqWA8uwM3YjQ0YQFGvRRzD83gA38VRLKhOQT+uxOdxKy5Fn+oFTuJF3Isn
#M 8AYWpNSBSkRIqWJNnIObcCc24Uw01Scwi0k8jkfwCt7DkuoU9OJS3IpduAJ9KKoVmMY47sUTmEJLSh2oRISUKtbAED6Kz2IrLsEgutRjCW9jHP
#M vwFH6NBYRq9eIS3IZdWI8+FNUKTGMcIxjDFFpS6kAlIqRUsYIerMFGbMdf4SIMoKF6i/gtvoOv4Tkcx5Lq9eIS3IZdWI8+FNUKTGMcIxjDFFpS
#M 6kAlIqRUgwZ6sQbX4jPYjA+iR/VaOIox3IsXcAKher24BLdhF9ajD0W1AtMYxwjGMIWWlDpQiQgp1aSBPlyIT+MObMAKFNVqYQpjGME4phGq14
#M tLcSt2YT36UFQrMI1xjGAMU2hJqQOViJBSjbrwAWzBHtyAVWioVgtv4AncixcxjVCtgn5chlvxeaxHL4pqBaYxjhGMYQotKXWgEhFSqlEDQ9iI
#M 23ETzkc/GiiqsYDDeAz34WXMIFSrC6vxcezEDnwIvaoXmMY4RjCGKbSk1IFKREipRgW9WIcbcRM+ggswhCaK5RWYxQQexCgOYU61CnpxGf4GO/
#M ARrEZT9QLTGMcIxjCFlpQ6UIkIKdWsgQGswwZci+uxHqvQZXkFpvFD/COexG/RUq2CQVyHu3AT1qIXRfUC0xjHCMYwhZaUOlCJCCm1QRf6cTau
#M xA7swMXotbwC7+JZ/D2+i7cRqlUwhBvxFQxjFRrqEZjGOEYwhim0pNSBSkRIqU0a6MUF+DTuxEcxgGL5BN7Gd/H3eBbvIlSrYAjDuAfDGEJRj8
#M A0xjGCMUyhJaUOVCJCSm3UxNm4CV/EJpyJLsunhd/iKfwjfogTCNUqGMIw7sEwcqSPZgAADtdJREFUhlDUIzCNcYxgDFNoSakDlYiQUhs1sBIf
#M x99iGy5ADxpooPjzLWEGv8CjeBgTmEWoVgMrsRlfwY0YQlGPwDTGMYIxTKElpQ5UIkJKbVTQiwuxBZ/C5ViJAQygGw1/usA8juJ5jOJZHEVLtR
#M roxbnYirtwHQZQ1CMwjXHciycwhZaUOlCJCCm1WReGcCmuwSU4F+twKc5GD4o/zSKO42U8hm9hEiexpBoFXRjAGlyJm7Adl6AXRT0C03gR/4Qx
#M TGEeIaUOUyJCSm1W0IUz8AGchbPxUWzBBqxC0+8V/7UlnMQknsI/4xW8jUXVaeIMXIJr8QlswEVYiS71CczgFTyEA3gN72IeIaUOUiJCSh2goI
#M EudOMMXIm/wRZciAE0UVDQQAPF+y1hBq/jeTyG53AUCwjVaGAQl2IYW3AVzsYKdKGo1xwO4zk8j5fxCxxHS0odpESElDpMQTfOxjW4EVfjXKxA
#M F/owhAE0UfzeEk7idbyAp/A8jmAGS6rTgw9iGJ/FdTgHPSgo6reIE3gD/4IDOIDXMCelDlIiQkodqKAHH8DFuBTnYxA9OAdX4EMYQpffm8Hr+B
#M EO4HkcwUksqU7BClyJz2EnLsMKFP+uoKhPYAnTOIRHMYqfYRYhpQ5RIkJKHaqgiQGsxBnoRS8+iE9gIy7EAAJv4sc4gB/iCKaxpFoFA1iPm/Ep
#M XIReFBR0oRfd6FKfwCx+gUfxMCZwEiGlDlEiQkodrKCgC10oaOIsXI6P4DKsQmAK4/gxfo2TWFS9gh6ci4/jelyAPhR0YSUuwBqsQEM9lnACr+
#M ARPI5fYgZLUuoQJSKkdAopKOjGEFbjA1iBwHuYwu8wgyX1aaAXq7EWK9FEQS8uwmZ8AmejqR6LOIZncT+exZtYQEipQ5SIkNIpqKCBJppo+L1F
#M LGARS+pX0EQ3ulBQ0I+rsAs7cAG61aOFo3gK/4Qf4T0sSamDlIiQ0imueL/QfsW/K+jHBuzGTlyAHvVoYQpjGME4phFS6iAlIqSUKlXQjw3YjZ
#M 1Yhx71aGEKYxjBOKYRUuogJSKklCpV0I8N2I2dWIce9WhhCmMYwTimEVLqICUipJQqVdCPDdiNnViHHvVoYQpjGME4phFS6iAlIqSUKlXQjw3Y
#M jZ1Yhx71aGEKYxjBOKYRUuogJSKklCpV0I8N2I2dWIce9WjhKMYwgnGcQEipg5SIkFKqVEE/NmA3dmIdetSjhd/iAP4JP8A7WJJSBykRIaVUqY
#M J+bMAXsRMXoEc9FnEcP8BefAdH0ZJSBykRIaVUqYIBfAy78RlcgG71CEzjJ3gQ/4xfYk5KHaREhJRSpbpwJq7HndiCNWiqR2AOv8AoHsIE5hBS
#M 6hAlIqSUKtWN8/Ep3I5rsRIN9ZnDJEaxDxOYRUipQ5SIkFKqVC8uwi24HR/GChT1mcMkRrEPE5hFSKlDlIiQUqpULy7BrdiFK9GHoj5zmMQo9m
#M ECswgpdYgSEVJKlerFJbgNu7AefSjqM4dJjGIfJjCLkFKHKBEhpVSpXlyC27AL69GHoj5zmMQo9mECswgpdYgSEVJKlerFJbgNu7AefSjqM4dJ
#M jGIfJjCLkFKHKBEhpVSpXlyC27AL69GHoj5z+CUewT78FLMIKXWIEhFSSpUp6MVluBVfwHr0oqjPPF7DY3gAB3ECIaUOUSJCSqkyBQP4ML6AW3
#M AxetWrhd/gO7gfz+EtLEqpQ5SIkFKqTANn4nrciS1Yi6Z6LeEdvIC9eApTWJBShygRIaVUmSbOxTZ8EddjJRrqFTiJl3EfvonDWJBShygRIaVU
#M mR5ciM/iDnwEK1DUKzCDg7gP+3EE81LqECUipJQqUdCPq3AHbsFF6FG/wAwOYi/24zDmpdQhSkRIKVWiYBDX425swwfQpX6BGRzEXuzHYcxLqU
#M OUiJBSqkTBEP4aX8FmrERRv8AMDmIv9uMw5qXUIUpESClVooH/3R6c/thdn3cAPd87i23GZjUuS3BNmpi0NCxhSRPAaWvACcS1CYYalLzrf5VI
#M E6lUBYEAobiNEJlQRD3ZKwwhohDKTkg8eJvB9szc+/SFJUcWZjE23B/D55wz8Pf4F1yPVWg+eYWD2IV7sQOvYF5ER7SqEhEfi1Gch5vxPVyNCT
#M SfvMJBPI17sQMvY15ER7SqEhGnXMMyrMd3cBvWY7nhKBzCs3gAj+BFHEaJ6IBWVSLilGtYiStxF76JCzFmeObxEnbgAezCHEpEB7SqEhGn3AjO
#M wddxFzbgXIwYnj5243Hcg53Yi4GIDmhVJSJOqYZluBibcBsuxyr0DE9hP3bih/gpZjAQ0QGtqkTEKTWCs3AVtmIj1mIczfAUDuBnmMQUZtAX0Q
#M GtqkTEKdOwDOtwM7biCpyOEcNVmMU0JjGFGfRFdECrKhFxyvSwEl/BHbgZF2EczXAVZjGNSUxhBn0RHdCqSkScMiM4GxvwPVyPs9AzfIVZTGMS
#M U5hBX0QHtKoSEafMGC7AJtyNqzCBZvgKs5jGJKYwg76IDmhVJSJOiYbT8CVsxVZ8Act1Q2EW05jEFGbQF9EBrapExCkxijW4DnfgepyLUd1QmM
#M U0JjGFGfRFdECrKhFx0no4DX+NzbgVl+A0NN1QmMU0JjGFGfRFdECrKhFx0kZxLq7HNlyPNRjVHYVZTGMSU5hBX0QHtKoSESelYRnW4RZ8B1/G
#M SvR0R2EW05jEFGbQF9EBrapExEnpYSUuw+34FtZhHE13FGYxjUlMYQZ9ER3QqkpEnJQRrMYNuAvX4xyM6JbCLKYxiSnMoC+iA1pViYiTMoYLsA
#M l34SqsRNMthVlMYxJTmEFfRAe0qhIRH1kPE1iPzdiCS7AcTbcUZjGNSUxhBn0RHdCqSkR8JA1juBA3YAv+DmswqnsKs5jGJKYwg76IDmhVJSI+
#M kh7OwBXYipuwDsvRdE9hFtOYxBRm0BfRAa2qRMRHMoYLcSNuxzU4EyO6qXAAP8MkpjCDvogOaFUlIk5YwzKsxxZsxZewAk03FfZhJ36IxzGDgY
#M gOaFUlIk5Ywypchm34FtZhXHct4o+Ywr/h59iHgYgOaFUlIk7YCM7BdbgTG7AGo7rrMF7AI3gQv8M7KBEd0KpKRJywMVyAm7AdV+F09HRT4SB+
#M i/vwI7yEwyI6olWViDhhY1iLW7Adl+M0NN1UOIhduBc78ArmRXREqyoRccLGsRa3Yjsuwwo03VQ4iF34d+zAq5gX0RGtqkTECWkYx8XYjDtwKV
#M ag6abCHJ7CvfgPvIoFER3RqkpEnJCGlbgUt2EzPo9lumuAvfgF7sNP8CYWRXREqyoRcUJGsQYbcCe+jtUY0V0LeBNTuB8/x170RXREqyoR8aE1
#M LMd6bMUWXIIVaLrrMF7CDtyPZzCHEtERrapExIfWw+m4FndhI87HqO4qHMILeBgP4jkcQonoiFZVIuJDG8P52IjtuAZnoKe7BtiHp/AQfoyXcV
#M hEh7SqEhEfSsMKXIKt2IIvYgWa7jqMl/EYHsFv8Db6IjqkVZWI+FB6OAvX4E78Iy7AmO4qHMCvcS8ew+uYR4nokFZVIuJDGceFuBHbcDXORE93
#M LeKP+AnuwS+wHwMRHdOqSkR8oIbTcAm24J+wHivQdFPhEJ7Hw3gQz+EwSkTHtKoSER9oBGfiWtyBjTgfY7prgH34Fe7DY3gDCyI6qFWViHhfDW
#M O4ADfiTlyNM9DTTYV5vIEpPIBfYi/6IjqoVZWIeF89nI5LsRm34AtYjqZ7Cn3swdPYgUfxIg6iRHRQqyoR8b7GcRE2YguuxjkY0Q3lWH3sw/N4
#M HI/iaexBX0RHtaoSEe+pYQUuxR24FRdjOZrhKfSxiD7KEYU5/B+exBR2YTcWUCI6qlWViHhPDRO4Et/FJlyAMcPTx2Hsw24cwKIj+tiL32Indm
#M E35lEiOqxVlYh4Tw2rcDW+i5twHkYNxwBzeA3P4lm8hXkUBpjFa3gJM5hHiei4VlUi4j2N4Gxch7uxAasxYjjm8QZ24jE8jbexiHLEAg7iIBZQ
#M Ij4FWlWJiPc0jrXYhG24EqvQ88krzOF3eAT/iRdwEAN/VigUSsSnRKsqEXFcDRO4FLfhVvwVlqP55PWxGzvxAJ7AW1hEifiUa1UlIo5rFOfia7
#M gdG3AeRg3HYfweP8LDeAZzGIhYAlpViYh36WEC6/FN3IpLsRI9n7zCHH6Ne/Ao3sSCiCWiVZWIeJdxXIhvYDO+ijUYMxyFA3gSP8B/YS8GIpaI
#M VlUi4hgNE7gc27AJ67AczXAU9uMJfB9PYD9KxBLRqkpEHGMEq7EBd+M6nI0Rw1PYjyfwfTyB/SgRS0SrKhFxjGVYh29jG/4WE2iGZ4B9eBw/wJ
#M M4gBKxRLSqEhFHNSzH3+AObMbnsQzN8CziD3gU/4pfYQ4lYoloVSUijmpYgS9jO76NtRj3ySnHKhzCc3gID+N5HBKxhLSqEhFHNZyGy7Edt+Ai
#M jPt4FQboYxGFcsQA+/EbPICf4g9YFLGEtKoSEUf1sApfwXbcjAsx5uO1iFn8CXtwGANHDLAHT2EKz2A/BiKWkFZVIuKoEazGdfhn3IBzMerjM8
#M Acfo9f4n+xHwNHDDCH1/EidmMBJWIJaVUlIo4aw/n4B2zDV3E2Rnx8FvEW/huP4CkcwMARhUUcwjtYQIlYYlpViYijRrEa12IzbsDnsAwNzftr
#M aD5YoVBYwGv4Me7HLsyh/FmhUCgRS1CrKhFxVA8r8Jf4GjbiMpyNETTH18M4lmEUhYEjyrEKfRzGIubxOh7DQ3gWB1EiPkNaVYmIY4xgAmtxJa
#M 7AGoyiebeGZViDz2ECCziERe/WxwH8CQcwj934H+zEKzgs4jOmVZWIeJcRrMBq/AVWYsTx9bAK63E5zsZ+zOAQBo61gLfxKmawgIPYjTcxi76I
#M z5hWVSLiuHoYxShGHF9DwwTW4ouYwB7sxkEMHGuAOezBO+ijsIgFDFAiPmNaVYmI99W8v4ZRTOB0jOAQ3sECyrsNsIi+Y5WIz6hWVSLipDX00E
#M PDAAOU4ysRcYxWVSIiIoatVZWIiIhha1UlIiJi2FpViYiIGLZWVSIiIoatVZWIiIhha1UlIiJi2P4fFZBFNYgKQ+EAAAAASUVORK5CYII=
