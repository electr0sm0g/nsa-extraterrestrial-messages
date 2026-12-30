"""Oliver's 1271-bit raster message (Callimahos 1966, Figs. 1 and 2).

What this module establishes, by computation only:

1. 1271 = 31 x 41 is a semiprime, so the stream fits exactly two rasters.
   Only the 41-column raster has dots in all four corners and a first row
   that is empty except for its two ends; it is also the more connected one.
2. The raster decoded from the printed bit string (Fig. 1) differs from the
   printed drawing (Fig. 2) in 11 cells. All 11 are extra 1-bits, confined
   to printed lines 9 and 11 of Fig. 1, in the "wavy line" area.
3. Fig. 2 has 250 dots. An independent description of the message
   (Freitas, *Xenology*, 1979, sec. 24.2.4) gives 250 pulses and 1021
   pauses, so the drawing is the faithful version and Fig. 1 is misprinted.
4. The numerals embedded in the picture are read by program: a marker dot
   followed by binary digits, least significant first.

Run:  python -m etdecode.pictogram [--svg results/pictogram.svg]

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import argparse
import io

from . import __author__, __email__, corpus, prepare_output

WIDTH, HEIGHT = 41, 31
INDEPENDENT_PULSE_COUNT = 250          # Freitas (1979): "250 pulses and 1021 pauses"

# Rows (0-based) that carry a planet; each has a marker dot in column 0, a
# 4-bit numeral in columns 1-4 and the planet itself in column 5.
PLANET_ROWS = (8, 11, 14, 17, 20, 23, 26, 29)


def factor_pairs(n):
    return [(a, n // a) for a in range(2, n) if n % a == 0]


def to_raster(bits, width):
    return [bits[i:i + width] for i in range(0, len(bits), width)]


def render(raster, on="█", off="·"):
    return "\n".join("".join(on if cell == "1" else off for cell in row) for row in raster)


def corners_set(raster):
    return [raster[r][c] == "1" for r in (0, -1) for c in (0, -1)]


def isolated_dots(raster):
    """Dots with no dot among their eight neighbours."""
    rows, cols = len(raster), len(raster[0])
    count = 0
    for r in range(rows):
        for c in range(cols):
            if raster[r][c] != "1":
                continue
            neighbours = [(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]
            if not any(0 <= y < rows and 0 <= x < cols and raster[y][x] == "1" for y, x in neighbours):
                count += 1
    return count


def vertical_links(raster):
    """Pairs of dots that touch across two consecutive rows (straight or diagonal)."""
    count = 0
    for upper, lower in zip(raster, raster[1:]):
        for c, cell in enumerate(upper):
            if cell == "1":
                count += sum(1 for d in (-1, 0, 1) if 0 <= c + d < len(lower) and lower[c + d] == "1")
    return count


def differences(bits, raster):
    """Cells where the printed bit string and the printed drawing disagree."""
    decoded = to_raster(bits, WIDTH)
    out = []
    for r in range(HEIGHT):
        for c in range(WIDTH):
            if decoded[r][c] != raster[r][c]:
                index = r * WIDTH + c
                out.append({
                    "bit": index,                              # 0-based position in the stream
                    "raster": (r, c),                          # 0-based row, column of the 41x31 raster
                    "printed": (index // 40 + 1, index % 40 + 1),   # 1-based line, column of Fig. 1
                    "fig1": decoded[r][c],
                    "fig2": raster[r][c],
                })
    return out


def read_numeral(row, marker_col, digits):
    """Value of `digits` binary digits right of the marker dot, least significant first."""
    if row[marker_col] != "1":
        raise ValueError("no marker dot in column %d" % marker_col)
    field = row[marker_col + 1:marker_col + 1 + digits]
    return sum(int(bit) << k for k, bit in enumerate(field)), field


def planets(raster):
    """[(row, numeral, planet dot present)] for the eight planet rows."""
    return [(r, read_numeral(raster[r], 0, 4)[0], raster[r][5] == "1") for r in PLANET_ROWS]


def electrons(raster, nucleus, radius):
    """Dots around a nucleus (the nucleus itself excluded), within the top band of the picture."""
    r0, c0 = nucleus
    return sum(1 for r in range(1, 8) for c in range(c0 - radius - 1, c0 + radius + 2)
               if raster[r][c] == "1" and (r, c) != (r0, c0))


ATOMS = (("left", (3, 12), 1), ("middle", (4, 20), 3), ("right", (4, 33), 4))
ELEMENT = {1: "hydrogen", 6: "carbon", 8: "oxygen"}


def analyse():
    """All facts reported by `main`, as a dictionary (used by the tests)."""
    bits, raster = corpus.oliver_bits(), corpus.oliver_raster()
    decoded = to_raster(bits, WIDTH)
    other = to_raster(bits, HEIGHT)
    bracket = [r for r in range(HEIGHT) if raster[r][WIDTH - 1] == "1" and 15 <= r <= 30]
    return {
        "length": len(bits),
        "factor_pairs": factor_pairs(len(bits)),
        "ones_fig1": bits.count("1"),
        "ones_fig2": sum(row.count("1") for row in raster),
        "corners": {WIDTH: corners_set(decoded), HEIGHT: corners_set(other)},
        "first_row_ones": {WIDTH: decoded[0].count("1"), HEIGHT: other[0].count("1")},
        "isolated": {WIDTH: isolated_dots(decoded), HEIGHT: isolated_dots(other)},
        "links": {WIDTH: vertical_links(decoded), HEIGHT: vertical_links(other)},
        "differences": differences(bits, raster),
        "planets": planets(raster),
        "hand_numeral": read_numeral(raster[13], 36, 3),
        "height_numeral": read_numeral(raster[22], 36, 4),
        "bracket_rows": (bracket[0], bracket[-1]),
        "pointing_arm": raster[17][7:10] == "111",        # the male figure's arm, on the row of planet 4
        "electrons": [(name, electrons(raster, nucleus, radius)) for name, nucleus, radius in ATOMS],
    }


def write_svg(raster, path, cell=14):
    """Write the raster as a standalone SVG picture."""
    margin = cell
    width, height = WIDTH * cell + 2 * margin, HEIGHT * cell + 2 * margin
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
             % (width, height, width, height),
             '<title>Oliver\'s 1271-bit pictogram, 41 x 31 raster</title>',
             '<desc>Drawn by etdecode. Author and contact: %s, %s</desc>' % (__author__, __email__),
             '<rect width="100%" height="100%" fill="#0b1020"/>']
    for r, row in enumerate(raster):
        for c, value in enumerate(row):
            if value == "1":
                parts.append('<circle cx="%d" cy="%d" r="%.1f" fill="#f4f1de"/>'
                             % (margin + c * cell + cell // 2, margin + r * cell + cell // 2, cell * 0.36))
    parts.append("</svg>")
    with io.open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m etdecode pictogram", description=__doc__.split("\n")[0])
    parser.add_argument("--svg", metavar="PATH", help="also write the corrected raster as an SVG file")
    args = parser.parse_args(argv)
    prepare_output()

    facts = analyse()
    raster = corpus.oliver_raster()
    print("OLIVER'S 1271-BIT MESSAGE (Callimahos 1966, Figs. 1-2)")
    print("=" * 78)
    print("Length: %d bits; factor pairs: %s" % (facts["length"], facts["factor_pairs"]))
    print("\nWhich of the two rasters?")
    print("  %-22s %12s %12s" % ("", "41 columns", "31 columns"))
    print("  %-22s %12s %12s" % ("corner dots", "%d of 4" % sum(facts["corners"][41]),
                                 "%d of 4" % sum(facts["corners"][31])))
    print("  %-22s %12d %12d" % ("dots in first row", facts["first_row_ones"][41], facts["first_row_ones"][31]))
    print("  %-22s %12d %12d" % ("touching, row to row", facts["links"][41], facts["links"][31]))
    print("  %-22s %12d %12d" % ("isolated dots", facts["isolated"][41], facts["isolated"][31]))
    print("  -> 41 columns x 31 rows: framed by four corner dots, first row empty in between.")

    print("\nFig. 1 (bit string) against Fig. 2 (drawing):")
    print("  1-bits in Fig. 1: %d; dots in Fig. 2: %d; independent count (Freitas 1979): %d"
          % (facts["ones_fig1"], facts["ones_fig2"], INDEPENDENT_PULSE_COUNT))
    print("  cells that differ: %d of %d" % (len(facts["differences"]), WIDTH * HEIGHT))
    for d in facts["differences"]:
        print("    bit %4d   Fig. 1 line %2d, column %2d   raster row %2d, column %2d   Fig. 1 = %s, Fig. 2 = %s"
              % ((d["bit"],) + d["printed"] + d["raster"] + (d["fig1"], d["fig2"])))
    print("  -> every difference is a 1 in Fig. 1 that is blank in Fig. 2; the drawing matches the")
    print("     independent count, so these 11 bits are misprints in Fig. 1.")

    print("\nThe pictogram (Fig. 2; equal to Fig. 1 with the 11 misprints removed):\n")
    print(render(raster))

    print("\nNumerals in the picture (marker dot, then binary digits, least significant first):")
    for row, value, dot in facts["planets"]:
        print("  row %2d: %s -> %d   planet dot in column 5: %s"
              % (row, raster[row][1:5], value, "yes" if dot else "NO"))
    value, field = facts["hand_numeral"]
    print("  row 13, column 36: %s -> %d   (above the raised hand of the right-hand figure)" % (field, value))
    value, field = facts["height_numeral"]
    print("  row 22, column 36: %s -> %d   (in the middle of the bracket on the right)" % (field, value))
    print("  bracket: rows %d to %d, the full height of the two adult figures" % facts["bracket_rows"])
    print("  the left-hand figure's arm lies on row 17, the row of planet 4: %s"
          % ("yes" if facts["pointing_arm"] else "NO"))
    print("\nAtoms along the top:")
    for name, count in facts["electrons"]:
        print("  %-6s nucleus with %d electron%s -> %s" % (name, count, "" if count == 1 else "s",
                                                           ELEMENT.get(count, "?")))
    if args.svg:
        write_svg(raster, args.svg)
        print("\nSVG written to %s" % args.svg)


if __name__ == "__main__":
    main()
