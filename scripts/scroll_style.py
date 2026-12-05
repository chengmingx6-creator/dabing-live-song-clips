"""Shared row choreography for the scrolling lyric preview and editable text tracks."""
from dataclasses import dataclass
from functools import lru_cache
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = Path('/Applications/VideoFusion-macOS.app/Contents/Resources/Font/SystemFont/zh-hans.ttf')
SYMBOL = FONT.with_name('NotoSansSymbols2-Regular.ttf')
# Left edge, center height relative to the focus, em pixels at 1080 wide, opacity.
SLOTS = {
    -2: (.106, -.090, 36, 0), -1: (.106, -.051, 38, .42),
     0: (.161, 0, 64, 1), 1: (.106, .051, 38, .75),
     2: (.106, .102, 38, .63), 3: (.106, .135, 38, 0),
}
TRACKS = {-2: '滚出', -1: '上一句', 0: '中文字幕', 1: '下一句', 2: '下两句', 4: '当前句指针'}

@lru_cache(maxsize=200)
def face(path, size):
    return ImageFont.truetype(str(path), size)

@dataclass(frozen=True)
class Row:
    slot: int
    value: str
    start: float
    end: float
    travel: float
    before: tuple
    after: tuple

    def at(self, progress):
        return tuple(a + (b-a)*progress for a,b in zip(self.before, self.after))

def layout(cues, focus=.61):
    for i, (cue, start, end) in enumerate(cues):
        connected = i > 0 and abs(cues[i-1][2]-start) < .001
        travel = min(8/30, (end-start)*.6)
        for slot in (-2, -1, 0, 1, 2):
            j = i + slot
            if not 0 <= j < len(cues) or (slot == -2 and not connected):
                continue
            value = cues[j][0]['text'].strip()
            unit = max(1, face(FONT, 100).getlength(value)/100)
            def position(k):
                x, offset, size, alpha = SLOTS[k]
                return x, focus+offset, min(size, 704/unit), alpha
            after = position(slot)
            before = position(slot+1) if connected else (*after[:3], 0)
            yield Row(slot, value, start, end, travel, before, after)
        marker = (.106, focus, 48, 1)
        marker_before = (.106, focus+SLOTS[1][1], 1, 0) if connected else (*marker[:3], 0)
        yield Row(4, '▶', start, end, travel, marker_before, marker)

def progress(row, t):
    p = max(0, min(1, (t-row.start)/row.travel))
    return 1-(1-p)**3

@lru_cache(maxsize=512)
def glyph(value, size):
    font = face(FONT, size)
    stroke = max(1, round(size*.027))
    bounds = font.getbbox(value, stroke_width=stroke)
    mask = Image.new('L', (bounds[2]-bounds[0]+6, bounds[3]-bounds[1]+6))
    ImageDraw.Draw(mask).text((3-bounds[0],3-bounds[1]), value, font=font, fill=255,
                              stroke_width=stroke, stroke_fill=255)
    layer = Image.new('RGBA', mask.size)
    shadow = Image.new('RGBA', mask.size, (15,12,15,0))
    shadow.putalpha(mask.point(lambda x: x*.63))
    layer.alpha_composite(shadow,(1,2))
    white = Image.new('RGBA', mask.size, 'white')
    white.putalpha(mask)
    layer.alpha_composite(white)
    return layer

def write_frames(pipe, cues, focus, size, top, height, duration):
    width, band = size
    rows = list(layout(cues, focus))
    blank = Image.new('RGBA', size)
    previous = None
    for f in range(math.ceil(duration*30)+1):
        t = f/30
        visible = [(r.slot,r.value,r.at(progress(r,t))) for r in rows if r.start <= t < r.end]
        if visible != previous:
            image = blank.copy()
            for slot, value, (x,y,px,alpha) in visible:
                if alpha <= 0:
                    continue
                cx, cy = round(x*width), round(y*height)-top
                px = max(1,round(px*min(width/1080,height/1600)))
                if slot == 4:
                    ImageDraw.Draw(image).polygon([(cx,cy-px//2),(cx+round(px*.82),cy),
                                                   (cx,cy+px//2)], fill=(255,255,255,round(255*alpha)))
                    continue
                layer = glyph(value, px)
                if alpha < 1:
                    layer = layer.copy()
                    layer.putalpha(layer.getchannel('A').point(lambda v: round(v*alpha)))
                image.alpha_composite(layer,(cx-3,cy-layer.height//2))
            data = image.tobytes()
            previous = visible
        pipe.write(data)

def add_native(timeline, cues, focus, text, bounds, keyframes):
    tracks = {slot: [] for slot in TRACKS}
    for row in layout(cues, focus):
        x,y,px,alpha = row.after
        font = SYMBOL if row.slot == 4 else FONT
        size = px/(5 if row.value.isascii() else 6.5)
        item = text(row.value,row.start,row.end,x,y,size,'FFFFFF',font,bold=True,
                    align='left',shadow_alpha=.5)
        half = bounds(row.value,x,y,size,font,'left')[0]-x
        frames = []
        for fraction in (0,.2,.4,.6,.8,1):
            sx,sy,sp,sa = row.at(1-(1-fraction)**3)
            scale = sp/px
            frames.append((row.travel*fraction, (2*(sx+half*scale)-1,1-2*sy,scale,sa)))
        item['common_keyframes'] = [keyframes(channel,[(t,v[i]) for t,v in frames])
            for i,channel in enumerate(('KFTypePositionX','KFTypePositionY','KFTypeScaleX','KFTypeGlobalAlpha'))]
        tracks[row.slot].append(item)
    for slot, items in tracks.items():
        timeline.track('text', TRACKS[slot], items)
