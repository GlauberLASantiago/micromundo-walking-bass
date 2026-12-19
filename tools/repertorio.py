"""Regera o repertório incorporado ao HTML a partir de MusicXML e MuseScore."""

import argparse
import json
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SONGS = {
    "Hour_of_Parting_The": ("parting", "The Hour of Parting"),
    "Jalousie": ("jalousie", "Jalousie"),
    "Softly_as_in_a_Morning_Sunrise": ("softly", "Softly, as in a Morning Sunrise"),
}
KINDS = {"major": "", "minor": "m", "dominant": "7", "minor-seventh": "m7",
         "major-seventh": "maj7", "major-sixth": "6", "minor-11th": "m11",
         "dominant-ninth": "9", "diminished": "dim",
         "minor-sixth": "m6", "augmented": "+", "diminished-seventh": "dim7"}
TYPES = ["whole", "half", "quarter", "eighth", "16th"]
TICKS = 12  # Por semínima. Representa exatamente colcheias e tercinas.


def read_score(path):
    if path.suffix == ".musicxml":
        return ET.parse(path).getroot()
    with ZipFile(path) as z:
        container = ET.fromstring(z.read("META-INF/container.xml"))
        xml = container.find(".//{*}rootfile").get("full-path")
        return ET.fromstring(z.read(xml))


def symbol(harmony):
    def name(tag):
        root = harmony.findtext(f"{tag}/{tag}-step")
        alt = int(harmony.findtext(f"{tag}/{tag}-alter", "0"))
        return root + {-1: "b", 0: "", 1: "#"}[alt]
    q = KINDS[harmony.findtext("kind")]
    degrees = tuple((int(d.findtext("degree-value")), int(d.findtext("degree-alter")),
                     d.findtext("degree-type")) for d in harmony.iter("degree"))
    if degrees:
        q = {("m7", ((5, -1, "alter"),)): "m7b5", ("7", ((5, 1, "alter"),)): "7#5",
             ("7", ((5, -1, "alter"),)): "7b5", ("7", ((9, -1, "add"),)): "7b9",
             ("7", ((4, 0, "add"), (3, 0, "subtract"))): "7sus"}[q, degrees]
    return name("root") + q + ("/" + name("bass") if harmony.find("bass") is not None else "")


def finish_bar(bar, length):
    assert 0 < length <= 4 * TICKS and length % (TICKS // 2) == 0
    bar["beats"] = (length + TICKS - 1) // TICKS
    if length % TICKS:
        bar["shortLast"] = True
    for name in ("changes", "off"):
        assert all(0 <= t < bar["beats"] for t in bar.get(name, {}))


def convert(path):
    score = read_score(path)
    parts = score.findall("part")
    assert len(parts) == 1
    part = parts[0]
    times = [(m.findtext("beats"), m.findtext("beat-type")) for m in part.iter("time")]
    if times not in ([("4", "4")], [("2", "4")]):
        raise ValueError(f"Compasso incompatível em {path.name}: {times}")
    double = times[0][0] == "2"
    assert not double or path.stem in ("Jalousie", "Softly_as_in_a_Morning_Sunrise")
    factor = 2 if double else 1
    assert len(part.findall(".//divisions")) == 1
    unit = Fraction(TICKS * factor, int(part.findtext(".//divisions")))

    def ticks(duration):
        result = int(duration) * unit
        # Algumas edições repartem 256 divisões em 85, 85 e 86 por tercina.
        assert abs(result - round(result)) < Fraction(1, 12)
        return round(result)

    if path.stem in SONGS:
        song_id, title = SONGS[path.stem]
        group, credit = "UAB UFSCar", score.findtext("identification/rights").strip()
    else:
        number, title = path.stem.split(" ", 1)
        song_id = "uva-" + number
        group = {"01": "Jazz e blues", "02": "Nova Orleans",
                 "03": "Repertório complementar"}[path.parent.parent.name[:2]]
        credit = "The Public Domain Song Anthology"
    bars = []
    for measure in part.findall("measure"):
        pos = length = 0
        notes, changes = [], {}
        bar = {"number": int(measure.get("number")), "notes": notes, "changes": changes}
        for element in measure:
            if element.tag == "backup":
                pos -= ticks(element.findtext("duration"))
                assert pos >= 0
            elif element.tag == "harmony":
                start = pos + ticks(element.findtext("offset", "0"))
                assert start % (TICKS // 2) == 0
                target = changes if start % TICKS == 0 else bar.setdefault("off", {})
                assert start // TICKS not in target
                target[start // TICKS] = symbol(element)
            elif element.tag == "direction":
                for sound in element.iter("sound"):
                    if sound.get("fine"):
                        bar["fine"] = True
                    if sound.get("dacapo") == "yes":
                        bar["daCapo"] = True
            elif element.tag == "barline":
                repeat = element.find("repeat")
                if repeat is not None:
                    bar[repeat.get("direction")] = True
                ending = element.find("ending")
                if ending is not None and ending.get("type") == "start":
                    bar["ending"] = int(ending.get("number"))
            elif element.tag == "note":
                assert element.find("grace") is None and element.find("chord") is None
                duration = ticks(element.findtext("duration"))
                kind = TYPES[TYPES.index(element.findtext("type")) - int(double)]
                event = {"at": pos, "ticks": duration, "type": kind}
                pitch = element.find("pitch")
                if pitch is not None:
                    event["step"] = "CDEFGAB".index(pitch.findtext("step"))
                    event["oct"] = int(pitch.findtext("octave"))
                    event["alter"] = int(pitch.findtext("alter", "0"))
                    if element.findtext("stem") == "down":
                        event["down"] = True
                    if element.find("accidental") is not None:
                        event["explicit"] = True
                if element.findtext("voice") == "2":
                    event["voice"] = 2
                if element.find("dot") is not None:
                    event["dot"] = len(element.findall("dot"))
                if element.find("time-modification") is not None:
                    assert element.findtext("time-modification/actual-notes") == "3"
                    assert element.findtext("time-modification/normal-notes") == "2"
                    event["triplet"] = True
                    marker = element.find("notations/tuplet")
                    if marker is not None:
                        event["tuplet"] = marker.get("type")
                if kind in ("16th", "eighth") and element.find("beam") is not None:
                    event["beam"] = element.findtext(f"beam[@number='{factor}']")
                    if kind == "16th":
                        event["beam2"] = element.findtext("beam[@number='2']")
                for slur in element.findall("notations/slur"):
                    event["slur" + slur.get("type").title()] = True
                for tie in element.findall("tie"):
                    event["tie" + tie.get("type").title()] = True
                expected = {"whole": 48, "half": 24, "quarter": 12, "eighth": 6, "16th": 3}[kind]
                if event.get("dot"):
                    expected *= 2 - Fraction(1, 2 ** event["dot"])
                if event.get("triplet"):
                    expected *= Fraction(2, 3)
                assert duration == expected
                notes.append(event)
                pos += duration
                length = max(pos, length)
            elif element.tag == "forward":
                pos += ticks(element.findtext("duration"))
        finish_bar(bar, length)
        bars.append(bar)
    tempo = part.find(".//sound[@tempo]")
    return dict(id=song_id, title=title, composer=score.findtext("identification/creator").strip(),
                group=group, credit=credit, original="/".join(times[0]),
                tempo=int(tempo.get("tempo")) if tempo is not None else 120,
                key=int(part.findtext(".//fifths")), mode=part.findtext(".//key/mode"), bars=bars)


def tpc(value):
    # MuseScore numera as alturas pelo ciclo de quintas, com Dó = 14.
    fifths = int(value) - 14
    step = (fifths * 4) % 7
    alter = (fifths + 1) // 7
    return step, alter


def tpc_name(value):
    step, alter = tpc(value)
    return "CDEFGAB"[step] + {-1: "b", 0: "", 1: "#"}[alter]


def musescore(path):
    root = ET.parse(path).find("Score")
    staff, = root.findall("Staff")
    time, = staff.findall(".//TimeSig")
    assert (time.findtext("sigN"), time.findtext("sigD")) == ("4", "4")
    meta = {e.get("name"): e.text for e in root.findall("metaTag")}
    bars = []
    pickup = staff.find("Measure").get("len") is not None
    for i, m in enumerate(staff.findall("Measure")):
        notes, changes = [], {}
        bar = dict(number=i + int(not pickup), notes=notes, changes=changes)
        pos = length = 0
        voice, = m.findall("voice")
        for e in voice:
            if e.tag == "location":
                pos += int(Fraction(e.findtext("fractions")) * 48)
            if e.tag == "Harmony":
                h = e.find("harmonyInfo")
                raw = h.findtext("name", "")
                quality = {"-7": "m7", "^": "maj7", "o7": "dim7", "07": "m7b5"}.get(raw, raw)
                bass = "/" + tpc_name(h.findtext("bass")) if h.find("bass") is not None else ""
                assert pos % TICKS == 0 and pos // TICKS not in changes
                changes[pos // TICKS] = tpc_name(h.findtext("root")) + quality + bass
            if e.tag not in ("Chord", "Rest"):
                continue
            kind = e.findtext("durationType")
            ticks = {"whole": 48, "half": 24, "quarter": 12, "eighth": 6}[kind]
            event = dict(at=pos, type=kind)
            if e.findtext("dots") == "1":
                event["dot"] = 1
                ticks = ticks * 3 // 2
            if e.tag == "Chord":
                note, = e.findall("Note")
                step, alter = tpc(note.findtext("tpc"))
                natural = int(note.findtext("pitch")) - alter
                assert natural % 12 == [0, 2, 4, 5, 7, 9, 11][step]
                event.update(step=step, oct=natural // 12 - 1, alter=alter)
                if natural >= 71:
                    event["down"] = True
                if note.find("Accidental") is not None:
                    event["explicit"] = True
                for tie in note.findall("Spanner[@type='Tie']"):
                    event["tieStart" if tie.find("next") is not None else "tieStop"] = True
            event["ticks"] = ticks
            notes.append(event)
            pos += ticks
            length = max(length, pos)
        assert length == Fraction(m.get("len", "1")) * 48
        finish_bar(bar, length)
        for j, a in enumerate(notes[:-1]):
            b = notes[j + 1]
            if (a["at"] % TICKS == 0 and a["ticks"] == b["ticks"] == 6
                    and "step" in a and "step" in b):
                a["beam"], b["beam"] = "begin", "end"
                a["down"] = b["down"] = a.get("down", False)
        bars.append(bar)
    composer = " & ".join(name.strip() for name in meta["composer"].split("&"))
    return dict(id=path.stem, title=meta["workTitle"], composer=composer,
                group="FreeDJazz", credit="freedjazz.org", original="4/4", tempo=120,
                key=int(staff.findtext(".//concertKey")), mode="major", bars=bars)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atualizar", action="store_true", help="Atualizar os dados no HTML")
    args = parser.parse_args()
    scores = [convert(next(ROOT.rglob(stem + ".mxl"))) for stem in SONGS]
    scores.extend(musescore(path) for path in sorted(ROOT.glob("*.mscx")))
    scores.extend(convert(path) for path in sorted(ROOT.glob("*/MusicXML/*.musicxml")))
    assert len(set(s["id"] for s in scores)) == len(scores)
    for song in scores:
        bars = song["bars"]
        print(song["title"], song["original"], "-> 4/4 |", len(bars), "compassos |",
              sum(len(m["notes"]) for m in bars), "figuras |",
              sum(len(m["changes"]) + len(m.get("off", {})) for m in bars), "cifras")
    data = json.dumps(scores, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = ROOT / "index.html"
    prefix, tail = html.read_text(encoding="utf-8").split("/* PARTITURAS */", 1)
    current, suffix = tail.split("/* FIM PARTITURAS */", 1)
    if args.atualizar:
        html.write_text(prefix + "/* PARTITURAS */\n" + data + "\n/* FIM PARTITURAS */" + suffix,
                        encoding="utf-8", newline="\n")
    else:
        assert current.strip() == data, "Execute python tools/repertorio.py --atualizar"


if __name__ == "__main__":
    main()
