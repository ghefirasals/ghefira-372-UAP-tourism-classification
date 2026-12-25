"""Gambar latar (SVG) yang warna dan tokohnya mengikuti hasil prediksi."""
import base64

# langit atas, langit bawah, bukit, warna aksen
THEMES = {
    "Couples":  ("#ff8fbf", "#ffe3ef", "#e85d97", "#d6246e"),
    "Solo":     ("#ffb23e", "#fff1c2", "#f27f2b", "#c2510a"),
    "Family":   ("#4fd0c4", "#e3fbf2", "#2fa37c", "#0f766e"),
    "Friends":  ("#a98bff", "#ffe4fb", "#7b5bd6", "#6d35c9"),
    "Business": ("#6fb7ff", "#e8f4ff", "#3f7fc4", "#1d5fa8"),
}
# tinggi tiap orang di latar
PEOPLE = {"Couples": [80, 74], "Solo": [82], "Family": [82, 76, 50, 42],
          "Friends": [74, 80, 70, 78], "Business": [82]}


def person(x, height, color):
    y = 830 - height
    return (f'<circle cx="{x}" cy="{y}" r="{height * .17}" fill="{color}"/>'
            f'<path d="M{x - height * .22} 830 Q{x} {y - height * .02} {x + height * .22} 830Z" fill="{color}"/>')


def scene(mode):
    top, bottom, hill, accent = THEMES[mode]
    people = "".join(person(90 + i * 42, h, accent) for i, h in enumerate(PEOPLE[mode]))
    if mode == "Couples":
        people += f'<path d="M111 712c-30-22-22-44-8-44 5 0 8 4 8 8 0-4 3-8 8-8 14 0 22 22-8 44Z" fill="{accent}"/>'
    if mode == "Business":
        people += f'<rect x="112" y="790" width="34" height="26" rx="3" fill="#3a2b2b"/>'
    clouds = "".join(f'<g fill="#fff" opacity=".9"><ellipse cx="{x}" cy="{y}" rx="90" ry="28"/>'
                     f'<circle cx="{x - 20}" cy="{y - 18}" r="34"/><circle cx="{x + 30}" cy="{y - 10}" r="26"/></g>'
                     for x, y in [(170, 150), (1190, 110), (1330, 290)])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMax slice">
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>
<rect width="1440" height="900" fill="url(#s)"/><circle cx="1110" cy="210" r="80" fill="#fff6b0"/>{clouds}
<path d="M330 700 670 390q30-25 60 0L1090 700Z" fill="{hill}" opacity=".55"/>
<rect y="650" width="1440" height="250" fill="#57c4dc"/>
<path d="M620 700h90M800 740h130M560 780h70" stroke="#fff" stroke-width="6" stroke-linecap="round"/>
<path d="M0 760Q250 690 560 830T1000 900H0Z" fill="#ffdf9e"/><path d="M820 900Q1100 650 1440 690V900Z" fill="{hill}"/>
<path d="M1300 760q-10-150 40-250" stroke="#8a5a3b" stroke-width="20" fill="none"/>
<path d="M1340 510q-90-60-150 30 90-30 150-20-60 30-60 100 30-60 75-85 50 20 60 80 20-80-55-100 70-10 110 30-30-80-115-50 10-50 80-60-80-30-95 75Z" fill="#2f9e5b"/>
{people}</svg>'''
    return base64.b64encode(svg.encode()).decode()


def theme_css(mode):
    accent = THEMES[mode][3]
    return (f':root {{ --accent: {accent}; }} .stApp {{ background: url("data:image/svg+xml;base64,{scene(mode)}") '
            'center bottom / cover fixed; }')
