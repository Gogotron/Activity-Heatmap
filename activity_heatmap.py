import json
import datetime
from PIL import Image, ImageDraw, ImageFont
import math


def extract_data(entries):
    data = dict()

    for entry in entries:
        date_string = entry['date']
        date = datetime.date.strptime(date_string, '%Y-%m-%d')

        data.setdefault(date, 0)
        data[date] += entry['value']

    return data


def position_to_date(i, j, last, weeks):
    return datetime.date.fromordinal(last.toordinal() - (weeks-1-i)*7 - (last.weekday()-j))


def draw_data(data, color_key, width=20, radius=None, border=None):
    if radius is None: radius = width // 10
    if border is None: border = width // 10

    first = sorted(data.keys())[0]
    last = sorted(data.keys())[-1]

    weeks = int(math.ceil((last-first).days / 7))
    if last.weekday() <= first.weekday():
        weeks += 1

    img = Image.new('RGB', (width*weeks, width*7), color_key['background'])
    draw = ImageDraw.Draw(img)

    for i in range(weeks):
        for j in range(7):
            date = position_to_date(i, j, last, weeks)
            if date < first or date > last:
                color = color_key['background']
            elif data.get(date, 0) == 0:
                color = color_key['empty']
            else:
                color = color_key['func'](data.get(date, 0))

            draw.rounded_rectangle(
                (i*width+border, j*width+border, (i+1)*width-border, (j+1)*width-border),
                fill=color,
                radius=radius,
            )

    return img


def add_borders(heatmap, data, bg_col, width=20):
    first = sorted(data.keys())[0]
    last = sorted(data.keys())[-1]
    weeks = int(math.ceil((last-first).days / 7))
    if last.weekday() <= first.weekday():
        weeks += 1

    origin = (int(width*1.2), int(width*1.2))
    img = Image.new('RGB', (width*weeks+origin[0], width*7+origin[1]), bg_col)
    img.paste(heatmap, origin)
    draw = ImageDraw.Draw(img)

    font = ImageFont.truetype("GitLabSans.woff2", size=int(width*0.7))
    for i, char in enumerate(['M', 'W', 'F', 'S']):
        draw.text((origin[0]//2, origin[1]+width//2+width*2*i), char, fill=(0,0,0), font=font, anchor='mm')

    for i in range(1, weeks):
        if position_to_date(i-1, 0, last, weeks).month != (date:=position_to_date(i, 0, last, weeks)).month:
            draw.text((origin[0]+i*width, origin[1]//2), date.strftime('%h'), fill=(0,0,0), font=font, anchor='lm')

    return img


def main():
    with open('distances.json', 'r') as f:
        data = extract_data(json.load(f))

    import numpy as np
    avg = np.mean(list(data.values()))
    def dist_to_col(dist):
        r = dist / avg
        if r < 1:
            r1 = 1
            r2 = 1 - r
        else:
            r1 = 1 - np.log(r)
            r2 = 0
        color = (int(255*r2), int(255*r1), int(255*r2))
        return color

    heatmap = draw_data(
        data,
        {
            'func': dist_to_col,
            'empty': (236, 236, 239),
            'background': (255, 255, 255),
        },
        width=50
    )
    img = add_borders(heatmap, data, (255, 255, 255), width=50)
    img.show()

if __name__ == '__main__':
    main()
