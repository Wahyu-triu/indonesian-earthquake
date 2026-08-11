"""Palet warna bersama (dipakai app.py & script figure), mengikuti panduan
dataviz: sequential single-hue biru untuk skala ordinal (level cluster),
warna categorical tetap urutannya untuk perbandingan non-ordinal.
"""

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"

CATEGORICAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"]

# ramp sequential biru, step -> hex (dari terang ke gelap)
SEQUENTIAL_BLUE_STEPS = [
    ("100", "#cde2fb"), ("150", "#b7d3f6"), ("200", "#9ec5f4"),
    ("250", "#86b6ef"), ("300", "#6da7ec"), ("350", "#5598e7"),
    ("400", "#3987e5"), ("450", "#2a78d6"), ("500", "#256abf"),
    ("550", "#1c5cab"), ("600", "#184f95"), ("650", "#104281"),
    ("700", "#0d366b"),
]

# untuk skala ordinal, step terluar (paling terang) minimal step 250
ORDINAL_STEPS = [s for s in SEQUENTIAL_BLUE_STEPS if int(s[0]) >= 250]


def get_ordinal_colors(n: int) -> list[str]:
    """Ambil n warna biru terurut (terang->gelap) dari ramp ordinal, spasi merata."""
    if n == 1:
        return [ORDINAL_STEPS[len(ORDINAL_STEPS) // 2][1]]
    idx = [round(i * (len(ORDINAL_STEPS) - 1) / (n - 1)) for i in range(n)]
    return [ORDINAL_STEPS[i][1] for i in idx]
