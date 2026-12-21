from __future__ import annotations

import csv
import os
from shutil import copyfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "dokumentacio"
FIGURES = DOCS / "abrak"
TESTS = DOCS / "teszteles"
DOCX_PATH = DOCS / "Luna_webalkalmazas_dokumentacio.docx"

TEST_CASES = [
    ("T01", "Indítás és alapnézet", "Nyissa meg a GitHub Pages címet.", "A Luna felülete, a kezelőgombok és a bolt megjelenik; a betöltési hibákat rögzítse."),
    ("T02", "Név megadása", "Írjon be ékezetet, írásjelet és 17 karakternél hosszabb nevet.", "Csak angol betű és szám marad, legfeljebb 16 karakter; a név mentése ellenőrizhető."),
    ("T03", "Üres név kezelése", "Törölje ki a nevet, majd kattintson a felületen kívülre.", "A korábbi név, vagy ha nincs ilyen, a Luna név áll vissza."),
    ("T04", "Etetés és várakozási idő", "Kattintson a Feed gombra, majd próbáljon ismét etetni.", "+250 RP és etetési animáció; a gomb kb. 30 másodpercig letiltott."),
    ("T05", "Itatás és várakozási idő", "Kattintson a Water gombra, majd próbálja újra.", "+150 RP és itatási animáció; a gomb kb. 30 másodpercig letiltott."),
    ("T06", "Simogatás", "Kattintson a Pet gombra.", "+1 RP és rövid animáció; az állapotjelzők frissülnek."),
    ("T07", "Bolt részleges keresése", "Keressen rá például a „bb” vagy „ra” részkarakterre.", "A részleges, sorrendtartó illesztés megjeleníti a megfelelő termékeket; találat nélkül üres állapot látszik."),
    ("T08", "Bolt rendezése", "Válasszon név szerinti, majd ár szerinti növekvő/csökkenő rendezést.", "A kártyák a kiválasztott szabály szerint rendeződnek; azonos árnál név dönt."),
    ("T09", "Étel/ruha kategória", "Váltson a Treats és Outfits fülek között, majd keressen.", "A megfelelő kategória látszik; a keresés és rendezés az aktív kategóriára vonatkozik."),
    ("T10", "Fizetőképes vásárlás", "Megfelelő RC-egyenleggel vásároljon egy ételt.", "Az ár levonódik, RP-jutalom jár, a kijelzett egyenlegek frissülnek."),
    ("T11", "Elégtelen egyenleg", "Válasszon az aktuális RC-egyenlegnél drágább terméket.", "Figyelmeztetés jelenik meg; a vásárlás nem von le RC-t."),
    ("T12", "Ruha megvásárlása és újratöltés", "Vásároljon egy ruhát, majd frissítse az oldalt ugyanabban a böngészőben.", "A ruha felvehető és a tulajdonlás/equip állapot localStorage-ban megmarad."),
    ("T13", "Mobil elrendezés és panelek", "Nyissa meg kb. 390–430 px széles nézetben; próbálja a Games és Shop gombokat.", "A mobil navigáció használható; panelváltáskor a másik panel bezár; levágást/átfedést jegyezze fel."),
    ("T14", "Minijáték-zárolás", "0 RP-vel nyissa meg a játékpanelt, majd növelje az RP-t a kijelzett küszöb fölé.", "A zár feloldási követelményt mutat; küszöb felett az overlay eltűnik."),
    ("T15", "Játékok közötti navigáció", "Lépjen előre és hátra a játékpanelen.", "Hat játék között körkörösen lehet váltani; a cím 1/6–6/6 értéke helyes."),
    ("T16", "Tic-Tac-Toe mezők és reset", "Kattintson mezőre, foglaltra újra, majd használja a resetet.", "Egy mező egyszer foglalható; Luna lép; reset üres táblát ad."),
    ("T17", "Memory párok és újrakezdés", "Fordítson fel két lapot; próbáljon egyező és eltérő párt, majd Restart.", "Egyező pár megmarad, eltérő visszafordul; teljes pártalálat jutalmaz; újraindítás kever."),
    ("T18", "Időzített játékok jutalma", "Futtassa a Sushi Tapot 15 mp-ig és a Cookie Catchert 20 mp-ig.", "Lejár az idő; a Sushi Tap pontonként 5 RC-t, a Catcher fogásonként 5 RC és 2 RP-t számol."),
    ("T19", "Fortune Cookie", "Nyomja meg a sütit tízszer, majd próbálja újra és használja a resetet.", "Tíz kattintásra üzenet és véletlen 30–80 RC, 20–50 RP jár; reset után újra használható."),
    ("T20", "Mentés és naplózás", "Módosítson adatot, majd ellenőrizze a teszt Supabase rekordot és Worker válaszait.", "Hiányzó kötelező mezőnél 400; érvényes mentés frissíti a pet adatot és az eseménynaplót."),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    filename = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(Path("C:/Windows/Fonts") / filename), size)


def draw_box(draw: ImageDraw.ImageDraw, box, fill, outline="#4A5275", radius=18, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def create_architecture_figure(path: Path) -> None:
    image = Image.new("RGB", (1800, 1040), "#F5F6FB")
    draw = ImageDraw.Draw(image)
    title = font(43, True)
    subtitle = font(23)
    heading = font(29, True)
    small = font(20)
    label = font(18, True)
    ink, muted = "#202744", "#4B5876"
    draw.text((70, 34), "Luna webalkalmazás – architektúra", fill=ink, font=title)
    draw.text((70, 91), "A weboldal, a mentési köztes réteg és az adatbázis kapcsolata", fill=muted, font=subtitle)

    browser = (65, 190, 545, 645)
    worker = (660, 190, 1140, 645)
    database = (1255, 190, 1735, 645)
    draw_box(draw, browser, "#FFFFFF", outline="#6976A5", radius=24, width=4)
    draw_box(draw, worker, "#EAF3FF", outline="#3978BE", radius=24, width=4)
    draw_box(draw, database, "#EDFAF3", outline="#29945E", radius=24, width=4)

    draw.text((100, 225), "Böngésző és weboldal", fill=ink, font=heading)
    draw.text((100, 285), "GitHub Pages", fill="#58668E", font=small)
    for y, line in enumerate([
        "HTML / CSS: felület és megjelenés",
        "JavaScript: játék, bolt, állapot",
        "Vendégkulcs: default_local_testing",
        "Ruhatár: jelenleg localStorage",
    ]):
        draw.text((100, 350 + y * 54), line, fill="#293451", font=small)

    draw.text((700, 225), "Cloudflare Worker", fill="#17375E", font=heading)
    draw.text((700, 285), "Szerveroldali API", fill="#3978BE", font=small)
    for y, line in enumerate([
        "POST /api/save",
        "POST /api/action",
        "Kérés- és mezőellenőrzés",
        "Szerveroldali adatbázis-kulcs",
    ]):
        draw.text((700, 350 + y * 54), line, fill="#293451", font=small)

    draw.text((1295, 225), "Supabase-adatbázis", fill="#145A38", font=heading)
    draw.text((1295, 285), "Táblák és összesítések", fill="#29945E", font=small)
    for y, line in enumerate([
        "pet_data – Luna állapota",
        "activity_log – eseménynapló",
        "user_guild_data – közösségi adatok",
        "user_global_data – összesített adatok",
        "RPC – számlálók frissítése",
    ]):
        draw.text((1295, 345 + y * 48), line, fill="#244936", font=small)

    def arrow(start: tuple[int, int], end: tuple[int, int], color: str) -> None:
        draw.line((*start, *end), fill=color, width=5)
        if abs(end[0] - start[0]) >= abs(end[1] - start[1]) and end[0] >= start[0]:
            head = [(end[0], end[1]), (end[0] - 18, end[1] - 12), (end[0] - 18, end[1] + 12)]
        elif abs(end[0] - start[0]) >= abs(end[1] - start[1]):
            head = [(end[0], end[1]), (end[0] + 18, end[1] - 12), (end[0] + 18, end[1] + 12)]
        elif end[1] >= start[1]:
            head = [(end[0], end[1]), (end[0] - 12, end[1] - 18), (end[0] + 12, end[1] - 18)]
        else:
            head = [(end[0], end[1]), (end[0] - 12, end[1] + 18), (end[0] + 12, end[1] + 18)]
        draw.polygon(head, fill=color)

    arrow((545, 410), (660, 410), "#58668E")
    arrow((1140, 410), (1255, 410), "#58668E")
    for x, text in ((562, "POST"), (1152, "REST")):
        draw.rounded_rectangle((x, 368, x + 80, 399), radius=12, fill="#F5F6FB")
        bounds = draw.textbbox((0, 0), text, font=label)
        draw.text((x + (80 - bounds[2] + bounds[0]) // 2, 373), text, fill=ink, font=label)

    arrow((1495, 645), (1495, 755), "#3978BE")
    draw.line((1495, 755, 305, 755), fill="#3978BE", width=5)
    arrow((305, 755), (305, 645), "#3978BE")
    read_label = "A böngésző közvetlenül olvassa a pet_data rekordot"
    bounds = draw.textbbox((0, 0), read_label, font=small)
    label_x = (1800 - (bounds[2] - bounds[0])) // 2
    draw.rounded_rectangle((label_x - 18, 775, label_x + bounds[2] - bounds[0] + 18, 812), radius=12, fill="#E8F0FB")
    draw.text((label_x, 780), read_label, fill="#294A70", font=small)

    draw.rounded_rectangle((65, 850, 1735, 920), radius=18, fill="#FFF6E7", outline="#D5A34A", width=2)
    draw.text((95, 872), "A közös vendégmentés szándékos: a webes látogatók ugyanazt a Luna-állapotot használják.", fill="#694B1E", font=small)
    draw.text((70, 950), "Terv: a ruhatár később localStorage helyett adatbázisba menthető. A Discord OAuth nem része ennek a webes ábrának.", fill=muted, font=small)
    image.save(path)


def create_ui_figure(path: Path) -> None:
    image = Image.new("RGB", (1600, 720), "#E9EAF2")
    draw = ImageDraw.Draw(image)
    h = font(30, True)
    body = font(21)
    draw.text((50, 25), "Asztali elrendezés – képernyőterv a HTML/CSS szerkezet alapján", fill="#242A43", font=h)
    draw_box(draw, (35, 100, 375, 640), "#20160F", outline="#8E5B32", radius=16)
    draw.text((85, 125), "Játékpanel", fill="#F2D79A", font=h)
    draw.text((72, 200), "1 / 6 · Tic-Tac-Toe", fill="#FFFFFF", font=body)
    for row in range(3):
        for col in range(3):
            x, y = 95 + col * 75, 265 + row * 75
            draw_box(draw, (x, y, x + 60, y + 60), "#3A2C22", outline="#8E5B32", radius=8, width=2)
    draw.text((65, 530), "6 beépített minijáték", fill="#E8D0B3", font=body)

    draw_box(draw, (510, 100, 1090, 640), "#FFFFFF", outline="#B7BED0", radius=16)
    draw.text((700, 130), "Luna", fill="#B9477A", font=font(48, True))
    pet = Image.open(ROOT / "imgs" / "raccoon.png").convert("RGBA")
    pet.thumbnail((330, 330))
    image.alpha_composite(pet, (640 + (320 - pet.width) // 2, 200)) if image.mode == "RGBA" else image.paste(pet, (640 + (320 - pet.width) // 2, 200), pet)
    for i, label in enumerate(["Etetés", "Itatás", "Simogatás"]):
        x = 590 + i * 165
        draw_box(draw, (x, 540, x + 145, 595), "#44365D", outline="#8170A5", radius=10, width=2)
        draw.text((x + 25, 551), label, fill="#FFFFFF", font=body)

    draw_box(draw, (1220, 100, 1565, 640), "#20160F", outline="#8E5B32", radius=16)
    draw.text((1285, 125), "Bolt és adatok", fill="#F2D79A", font=h)
    for i, line in enumerate(["RC egyenleg", "Keresés + rendezés", "Treats / Outfits", "Termékkártyák", "Kapcsolati szint", "Kapcsolati pontok"]):
        draw_box(draw, (1250, 205 + i * 62, 1535, 250 + i * 62), "#35251B", outline="#69462E", radius=8, width=2)
        draw.text((1265, 214 + i * 62), line, fill="#F4E7D5", font=body)
    image.save(path)


def create_outfit_figure(path: Path) -> None:
    outfits = [
        ("Classic", ROOT / "imgs" / "raccoon.png"),
        ("Cyberpunk", ROOT / "outfits/cyberpunk/idle-techware.png"),
        ("Lofi", ROOT / "outfits/lofi/idle-lofi.png"),
        ("Japanese", ROOT / "outfits/japanese/idle-japanese.png"),
        ("Fantasy", ROOT / "outfits/fantasy/idle-fantasy.png"),
        ("Cute", ROOT / "outfits/cute/idle-cute.png"),
        ("Christmas outfit", ROOT / "outfits/christmas/idle-xmas.png"),
    ]
    image = Image.new("RGB", (1500, 870), "#F6F4FA")
    draw = ImageDraw.Draw(image)
    draw.text((50, 25), "Luna ruhatára – álló karakterképek a projekt assetjeiből", fill="#242A43", font=font(30, True))
    card_w, card_h = 330, 340
    for i, (name, source) in enumerate(outfits):
        row, col = divmod(i, 4)
        x, y = 45 + col * 360, 95 + row * 365
        draw_box(draw, (x, y, x + card_w, y + card_h), "#FFFFFF", outline="#D5D4E1", radius=18, width=2)
        character = Image.open(source).convert("RGBA")
        character.thumbnail((260, 260))
        image.paste(character, (x + (card_w - character.width) // 2, y + 20), character)
        label = font(23, True)
        bounds = draw.textbbox((0, 0), name, font=label)
        draw.text((x + (card_w - (bounds[2] - bounds[0])) // 2, y + 292), name, fill="#323953", font=label)
    image.save(path)


def shade(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    properties = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    properties.append(repeat)


def add_page_field(paragraph) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, instruction, separate, text, end):
        run._r.append(element)


def add_body(doc: Document, text: str, *, bold_prefix: str | None = None):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_after = Pt(5)
    if bold_prefix and text.startswith(bold_prefix):
        paragraph.add_run(bold_prefix).bold = True
        paragraph.add_run(text[len(bold_prefix):])
    else:
        paragraph.add_run(text)
    return paragraph


def add_bullets(doc: Document, items: list[str], compact=False):
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.left_indent = Cm(0.7)
        paragraph.paragraph_format.first_line_indent = Cm(-0.25)
        paragraph.paragraph_format.line_spacing = 1.25 if compact else 1.5
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.add_run(item)


def add_heading(doc: Document, text: str, level=1):
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    paragraph.add_run(text)
    return paragraph


def add_caption(doc: Document, text: str):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(10)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], *, font_size=9.5, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_repeat_table_header(table.rows[0])
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        shade(cell, "293451")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(header)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(255, 255, 255)
        if widths:
            cell.width = Cm(widths[index])
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cell = cells[index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=55, bottom=55)
            if row_index % 2:
                shade(cell, "F0F2F7")
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(str(value))
            run.font.name = "Times New Roman"
            run.font.size = Pt(font_size)
            if widths:
                cell.width = Cm(widths[index])
    return table


def add_code(doc: Document, text: str):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shade(cell, "F0F2F7")
    set_cell_margins(cell, top=100, start=160, bottom=100, end=160)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8.7)


def add_picture(doc: Document, path: Path, width: float):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.add_run().add_picture(str(path), width=Cm(width))


def make_test_csv() -> None:
    TESTS.mkdir(parents=True, exist_ok=True)
    path = TESTS / "funkcionalis_tesztesetek.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Azonosító", "Funkció", "Előfeltétel / lépések", "Elvárt eredmény", "Tényleges eredmény", "Státusz"])
        for test_id, name, steps, expected in TEST_CASES:
            writer.writerow([test_id, name, steps, expected, "Kitöltendő a végrehajtás után", "Nem futtatott"])


def build_document() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    create_architecture_figure(FIGURES / "webes_architektura.png")
    copyfile(FIGURES / "webes_architektura.png", FIGURES / "architektura-forras.png")
    create_ui_figure(FIGURES / "kepernyoterv_asztali.png")
    create_outfit_figure(FIGURES / "luna_outfitok.png")
    make_test_csv()

    doc = Document()
    view = OxmlElement("w:view")
    view.set(qn("w:val"), "print")
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.addprevious(view)
    else:
        doc.settings.element.insert(0, view)
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.8)
    section.footer_distance = Cm(0.8)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(5)
    for level, size, alignment in ((1, 14, WD_ALIGN_PARAGRAPH.CENTER), (2, 14, WD_ALIGN_PARAGRAPH.LEFT), (3, 12, WD_ALIGN_PARAGRAPH.LEFT)):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(37, 46, 70)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.alignment = alignment
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(2)
        style.paragraph_format.space_after = Pt(8)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.space_after = Pt(0)
    header_run = header.add_run("LUNA  •  WEBALKALMAZÁS DOKUMENTÁCIÓ")
    header_run.font.name = "Times New Roman"
    header_run.font.size = Pt(8)
    header_run.font.color.rgb = RGBColor(110, 117, 135)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_after = Pt(0)
    add_page_field(footer)
    for run in footer.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)

    def page(title: str, subtitle: str | None = None):
        doc.add_page_break()
        add_heading(doc, title, 1)
        if subtitle:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(10)
            r = p.add_run(subtitle)
            r.italic = True
            r.font.size = Pt(10)

    # 1. Borító
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(55)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run("LUNA")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(30)
    r.font.color.rgb = RGBColor(67, 52, 94)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("Virtuális társállat webalkalmazás")
    r.font.name = "Times New Roman"
    r.font.size = Pt(19)
    r.bold = True
    add_caption(doc, "Mini „Vizsgaremek” – projekt dokumentáció")
    add_picture(doc, ROOT / "imgs" / "raccoon.png", 7.0)
    add_caption(doc, "Luna – a projekt karaktere")
    add_body(doc, "A dokumentáció a Luna projekt weboldali részét mutatja be. A külön Discord Activity-részt nem tárgyalja, kivéve ott, ahol a közös mentési háttér megértéséhez ez szükséges.")
    add_body(doc, "Készítette: [CSAPATTAGOK NEVE]     Osztály: [OSZTÁLY]     Iskola: [ISKOLA]")
    add_body(doc, "Dátum: 2026. december 21.     Verzió: 1.0 – szerkesztésre előkészített")
    add_body(doc, "Élő oldal: https://dayana3333.github.io/Luna-Website/   |   Forráskód: https://github.com/Dayana3333/Luna-Website")

    # 2. Tartalomjegyzék és olvasási útmutató
    page("Tartalom és a dokumentum kerete")
    add_body(doc, "Ez a dokumentum a megvalósított webalkalmazás műszaki és funkcionális áttekintése. A leírás forrása a GitHub-repozitóriumban található HTML-, CSS- és JavaScript-kód, a mellékelt Worker-kód, a Supabase-oszloplista, a webes folyamat alapján készített architektúraábra és a megadott Trello-kép. Ahol a forrás nem ad bizonyítékot, ott kitöltendő vagy ellenőrzendő jelölést használunk.")
    add_table(doc, ["Fejezet", "Oldal"], [
        ["1. Bevezetés", "3"], ["2. Követelményspecifikáció", "4–5"],
        ["3. Tervezés és képernyők", "6–7"], ["4. Használt technológiák", "8"],
        ["5. Megvalósítás: felület és logika", "9–12"], ["Adatmodell és háttér API", "13–14"],
        ["Minőség, biztonság, korlátok", "15–16"], ["6. Tesztelési terv és tesztesetek", "17–19"],
        ["7–10. Csapatmunka, összegzés, források, melléklet", "20"],
    ], font_size=10, widths=[12.3, 4.2])
    add_heading(doc, "A webes hatókör", 2)
    add_body(doc, "A webes változat a GitHub Pages-en elérhető felület, a böngészőben futó játéklogika, a helyi ruhatár-mentés, valamint a Supabase/Cloudflare Worker adatmentési útvonala. A kód ugyanakkor egy nagyobb közös projektből származik. A Discord SDK, az OAuth és az Activity-beállítások nem képezik e dokumentáció tárgyát.")
    add_body(doc, "A szerkeszthető DOCX az elsődleges munkapéldány. A PDF ugyanennek a fájlnak az exportja; a hiányzó csapatadatok, a futtatásra váró teszteredmények és a követelménybeli eltérések a véglegesítés előtt kitöltendők.")

    # 3. Bevezetés
    page("1. Bevezetés", "A projekt célja, problémája és használati helyzete")
    add_heading(doc, "A program célja", 2)
    add_body(doc, "A Luna egy könnyed, böngészőből használható virtuális társállat-alkalmazás. A felhasználó egy mosómedve-szerű karakterről gondoskodik: eteti, itatja és simogatja, közben kapcsolatpontot és játékbeli pénzt gyűjt. A boltban ételeket és ruhákat kereshet, a minijátékok pedig további interakciót adnak.")
    add_heading(doc, "Milyen problémát old meg?", 2)
    add_body(doc, "A projekt nem egy mindennapi ügyintézési problémát automatizál, hanem egy egyszerű, közös élményt kínál: a statikus weboldal helyett állapotot kezel, visszajelzést ad és rövid játékmeneteket fűz egy karakter köré. A felhasználó számára azonnali vizuális reakciót, célokat (kapcsolati szintek és játékfeloldások), valamint gyűjthető kozmetikai elemeket ad.")
    add_heading(doc, "A dokumentált rendszer határai", 2)
    add_body(doc, "Az önálló weboldal nem igényel Discord-belépést a kliensoldali indításhoz; a webes vendégmód a közös `default_local_testing` kulcsot használja, ezért a látogatók ugyanazt a Luna-állapotot látják és módosítják. Ez szándékos, közös vendégélmény. Nincs külön webes felhasználói fiók vagy admin felület.")
    add_body(doc, "A megvásárolt outfit és a felszerelés jelenleg a böngésző `localStorage` tárhelyére kerül, ezért nem szinkronizálódik másik eszközre. Ez ideiglenes megoldás; a csapat jövőbeli terve a ruhatár adatbázisba mentése.")
    add_heading(doc, "Projektlinkek", 2)
    add_bullets(doc, ["Weboldal: https://dayana3333.github.io/Luna-Website/", "GitHub: https://github.com/Dayana3333/Luna-Website", "Trello: https://trello.com/b/xMuzRv77"], compact=True)

    # 4. Követelményspecifikáció
    page("2. Követelményspecifikáció", "Célcsoport, felhasználói igények és funkciók")
    add_heading(doc, "Célcsoport", 2)
    add_body(doc, "Elsődleges célcsoport azok a játékosok, akik rövid, könnyen megérthető, állatgondozásra és gyűjtögetésre épülő böngészős élményt keresnek. A felület angol gombfeliratokat használ, ezért angol nyelvű alapvető szókincs előnyt jelent. A játék egyszerű műveletei miatt új felhasználók számára is áttekinthető.")
    add_heading(doc, "Fő felhasználói folyamat", 2)
    add_table(doc, ["Lépés", "Felhasználói művelet", "Rendszer-visszajelzés"], [
        ["1", "Megnyitja a weboldalt, áttekinti Lunát és a panelek tartalmát.", "A karakter, a bolt, a minijáték-panel és az állapotmezők láthatók."],
        ["2", "Etet, itat vagy simogat.", "Animáció és RP-változás; az etetés/itatás időkorlátot kap."],
        ["3", "Keres vagy rendez a boltban.", "A terméklista a lekérdezéshez és sorrendhez igazodik."],
        ["4", "Vásárol vagy ruhát vált.", "RC levonás, RP-jutalom, karakterkép és megjelenített egyenleg frissül."],
        ["5", "Minijátékot választ és játszik.", "Küszöb, állapotüzenet és a játék szabályai szerint jutalom jelenik meg."],
    ], font_size=9.5, widths=[1.0, 7.4, 8.1])
    add_heading(doc, "Nem funkcionális elvárások", 2)
    add_body(doc, "A kezelőfelület egyetlen oldalon működik, reszponzív CSS-szabályokat használ, és helyi grafikai eszközökkel, betűkészletekkel és hangfájllal dolgozik. Az állapot- és naplóadatok külső szolgáltatásban vannak. A böngészőben történő megjelenés önmagában nem bizonyítja, hogy a mentési szolgáltatások minden környezetben elérhetők; ezt külön tesztelni kell.")

    # 5. Funkcionális követelmények és megfelelés
    page("2.1 Funkcionális követelmények és megfelelési ellenőrzés")
    add_body(doc, "Az alábbi táblázat a kiírás minimumait veti össze a jelenlegi forráskóddal. A dokumentum nem állítja, hogy minden pont teljesült: a repo vizsgálata alapján két egyértelmű eltérés és egy végrehajtandó ellenőrzés marad.")
    add_table(doc, ["Kiírási pont", "A kódban látható megoldás", "Állapot / teendő"], [
        ["Adatok megjelenítése", "Luna neve, RC, RP, szint, termékek és játékállapotok.", "Megvalósított felületi elemek; működés tesztelendő."],
        ["Adat létrehozása", "Hiányzó pet rekord esetén alapértékekkel mentési kérés indul.", "Kódban szerepel; adatbázison ellenőrizendő."],
        ["Módosítás", "Állapot- és számlálómódosítás Worker/API segítségével.", "Megvalósított mentési útvonal; tesztelendő."],
        ["Törlés", "A webes felületen nincs törlési művelet vagy rekordtörlő képernyő.", "Hiányzik; egyeztetni kell, kötelező-e a weboldalon."],
        ["Adatbázis", "Supabase REST/JS kliens; Worker mentés.", "Használat látszik a kódban."],
        ["Keresés/szűrés/rendezés", "Bolt fuzzy keresése és név/ár szerinti rendezése.", "Megvalósítottnak látszik; funkcionálisan tesztelendő."],
        ["Hibás/hiányos bevitel", "Névkarakterek és hossz korlátozása; üres név visszaállítása.", "Részben kezelt; minden adatmezőre nem vonatkozik."],
        ["Reszponzivitás", "CSS media query-k, mobil panelgombok és touch-detekció.", "Kódban támogatott; valós eszközön igazolandó."],
        ["Bootstrap", "A HTML nem tölt be Bootstrapet, a megjelenés saját CSS.", "A kiírás szerint eltérés; tanári egyeztetés vagy pótlás szükséges."],
    ], font_size=8.7, widths=[3.5, 7.7, 5.3])
    add_body(doc, "A tanári kiírás 10–20 különböző funkcionális tesztesetet kér. A következő fejezetek 20 külön esetet készítenek elő, de ezek végrehajtását a csapatnak kell rögzítenie. A dokumentált teszteset nem azonos a sikeresen lefuttatott teszttel.")

    # 6. Tervezés / képernyőterv
    page("3. Tervezés: képernyőterv és modulok")
    add_body(doc, "Az oldal egyoldalas felépítésű. Asztali szélességen a minijáték-panel balra, a főállat-kártya középen, a bolt és az egyenlegpanel jobbra kerül. Keskeny nézetben a panelek mobilgombokkal nyithatók és zárhatók, a fő karakter a középpontban marad.")
    add_picture(doc, FIGURES / "kepernyoterv_asztali.png", 16.7)
    add_caption(doc, "1. ábra – Asztali képernyőterv a meglévő HTML-elemek és CSS-elrendezés alapján; nem futás közben készített képernyőkép.")
    add_heading(doc, "A felület fő moduljai", 2)
    add_bullets(doc, [
        "Karaktermodul: név, mosómedve-kép, etetés, itatás, simogatás és animáció.",
        "Állapotmodul: RC-egyenleg, kapcsolati pont és szint megjelenítése.",
        "Boltmodul: Treats és Outfits fülek, kereső, rendező, kártyák és vásárlás/felszerelés.",
        "Játékmodul: hat játék, lapozás, zárolási réteg és játékállapot.",
        "Hangmodul: a helyi lofi hang ki-/bekapcsolása.",
    ], compact=True)
    add_body(doc, "A mellékelt ábra szemléltető vázlat. A végleges beadandó előtt, ha a tanár tényleges képernyőfotót vár, cseréljétek vagy egészítsétek ki a megfelelő élő weboldalról készített képpel.")

    # 7. Architektúra
    page("3.1 Alkalmazásfelépítés és adatfolyam")
    add_body(doc, "A webes felület statikus GitHub Pages tárhelyről töltődik be. A JavaScript közvetlenül olvassa a pet adatot a Supabase publikus klienskulcsával, a mentési és eseménynaplózási műveleteket pedig Cloudflare Worker végpontokra küldi. A Worker a környezeti változóiban tárolt szerveroldali Supabase-kulccsal továbbítja a kéréseket.")
    add_picture(doc, FIGURES / "webes_architektura.png", 16.8)
    add_caption(doc, "2. ábra – A weboldalra leszűkített architektúra és mentési adatfolyam.")
    add_heading(doc, "A diagram olvasata", 2)
    add_body(doc, "Böngészőből történő olvasás: `pet_data` tábla lekérdezése `guild_id` alapján. Mentéskor: `/api/save` pet rekordot ír és számláló RPC-t hív. Esemény naplózásakor: `/api/action` beszúrja az `activity_log` sort, majd frissíti a közösségi és globális statisztikát. A ruhatár helyi böngészőtárban marad; nem része a Supabase-szinkronnak.")
    add_body(doc, "A mellékelt eredeti architektúrakép a Discord Activity-t is feltünteti. Ez a dokumentum csak annyiban utal a közös Workerre, hogy a forráskód egyes komponensei közösek; az OAuth token-csere és az Activity indítása nem webes követelmény.")

    # 8. Technológiák
    page("4. Használt technológiák")
    add_table(doc, ["Technológia", "Hol található / szerepe", "Megjegyzés"], [
        ["HTML5", "`index.html`: felület, panelek, gombok, termék- és játékhelyek.", "A dokumentum és a felület nyelve angol."],
        ["CSS3", "`style/style.css`: elrendezés, animációk, témaszínek, media query-k.", "Saját stíluslap; Bootstrap-hivatkozás nem található."],
        ["JavaScript (ES modul)", "`config/config.js`, `config/themes.js`.", "Játéklogika, eseménykezelés, bolt és adathívások."],
        ["Supabase", "`vendor/supabase.js` és projektbeállítás.", "Pet rekord olvasása; adatbázis-táblák és RPC-k."],
        ["Cloudflare Workers", "`worker.js`.", "Mentési/naplózási API, Supabase felé szerveroldali kérések."],
        ["GitHub Pages / Git", "Webtárhely és verziókezelés.", "Repo és publikált oldal a dokumentum címlapján."],
        ["Böngésző API-k", "localStorage, Audio, DOM, Date, timers.", "Ruhatár, lofi lejátszás, animáció és időzítés."],
    ], font_size=9.1, widths=[3.0, 7.9, 5.6])
    add_heading(doc, "Projektstruktúra – dokumentáció szempontból releváns", 2)
    add_code(doc, "index.html                 fő webes felület\nstyle/style.css            egyedi megjelenés és reszponzivitás\nconfig/config.js           webes logika, adathívások, játékok\nconfig/themes.js           klasszikus / karácsonyi témaválasztás\nworker.js                  mentési és napló API\nsupabase_structure.md      táblák oszlopainak leírása\nimgs/, outfits/, themes/   karakter-, termék-, ruha- és háttérképek\naudio/                     lofi hangfájl")
    add_body(doc, "A projekthez mellékelt `discord-build` könyvtár a másik projekt-részhez tartozó csomagokat tartalmaz. E dokumentum a Discord-rész forráskódját és működését nem ismerteti.")

    # 9. Reszponzivitás és témák
    page("5.1 Felület, reszponzivitás és szezonális téma")
    add_heading(doc, "Reszponzív viselkedés", 2)
    add_body(doc, "A CSS 768 és 900 pixeles töréspontokat, a HTML pedig viewport metaadatot és érintéses eszközök felismerését használ. Keskeny képernyőn a bolt és a minijáték-panel mobilgombokkal nyitható; a panel bezárógombja visszaállítja a főnézetet. A „reszponzív” megvalósítás kódbeli bizonyíték, nem helyettesíti a telefonon végzett ellenőrzést.")
    add_heading(doc, "Téma és dátumkezelés", 2)
    add_body(doc, "A `config/themes.js` `getActiveTheme()` függvénye decemberben a karácsonyi, az év többi részében a klasszikus témát választja. A `THEME_OVERRIDE` jelenleg `null`, ezért nincs kényszerített téma; január 1-jén a dátumvizsgálat automatikusan visszatér a klasszikus megjelenéshez. A dokumentációban és a mellékelt képernyőterven a klasszikus színvilág szerepel. A karácsonyi háttér decemberben mobilon ismert hibát mutathat; ennek telefonos megjelenését nem állítjuk hibátlannak.")
    add_heading(doc, "Képernyőképek a véglegesítéshez", 2)
    add_body(doc, "A repo kódjának átmeneti, külön másolatában készült klasszikus témájú böngésző-előnézet nem adott megbízható futási képernyőképet az összes asset betöltéséről. Ezért a dokumentum képernyőtervet használ, nem állítja róla, hogy valódi screenshot. A csapat teendője: a közzétett weboldalról készítsen egy asztali és egy mobil képernyőképet klasszikus témában, és helyezze el a `dokumentacio/abrak` mappában. Karácsonyi outfit megjelenhet, karácsonyi háttér ne szerepeljen.")
    add_bullets(doc, ["Outfit-galéria: a projektben lévő képfájlokból készült illusztráció; a karácsonyi ruhát is mutatja.", "A screenshotok készítésekor `THEME_OVERRIDE`-ot ne hagyjátok módosítva az eredeti kódban; a forrás jelenleg `null` értékű."], compact=True)

    # 10. Pet és kapcsolati rendszer
    page("5.2 Karakter, interakciók és kapcsolati szintek")
    add_body(doc, "A karakter három gondozási művelettel reagál: Feed, Water és Pet. Az etetés +250, az itatás +150, a simogatás +1 kapcsolati pontot ad. Etetés és itatás esetén a kliens 30 másodperces gombtiltást indít; a karakter a műveletnek megfelelő képet és animációt kap, majd visszatér az alapállapothoz. Öt perc inaktivitás után alvó pózra vált.")
    add_table(doc, ["Szint", "Név", "Eléréshez szükséges RP"], [
        ["1", "Strangers", "0"], ["2", "Acquaintances", "1 000"], ["3", "Friends", "5 000"],
        ["4", "Good Friends", "15 000"], ["5", "Close Friends", "40 000"],
        ["6", "Besto Frendo", "100 000"], ["7", "Inseparable", "250 000"], ["8", "Soulmates", "600 000"],
    ], font_size=9.5, widths=[2.0, 7.0, 7.5])
    add_heading(doc, "Állapot és visszajelzés", 2)
    add_body(doc, "Az `UpdateUI()` frissíti a Raccooin-egyenleget, a kapcsolati pontot, a szint nevét és a játékpanel feloldási állapotát. A `PlayAnimation()` felébreszti a karaktert, ideiglenesen átállítja a pózt, majd az időzítő végén visszaállítja az alapképet. A fejlődés adatbázisba mentése `SavePetData()` hívással történik; a jelenlegi implementáció a műveleti eseményeket is naplózza.")
    add_body(doc, "A karakter neve szerkeszthető szövegmező: a bemenetből az angol betűk és számjegyek maradnak meg, a maximum 16 karakter. A mentés gépelés után késleltetett, fókuszvesztéskor az üres név visszaáll az utolsó ismert értékre vagy a Luna alapnévre.")

    # 11. Bolt, keresés, ruhák
    page("5.3 Bolt, keresés és ruhatár")
    add_body(doc, "A bolt Treats és Outfits kategóriát kínál. A kezelő keresőmezője nem egyszerű teljes szöveges egyezést használ: a `fuzzySearch()` a keresőkifejezés karaktereit a terméknévben, sorrendben keresi. Ezért a rövidebb részlet – például „ra” a Ramen névben – is találat lehet.")
    add_bullets(doc, ["Név szerinti sorrend: A–Z és Z–A.", "Ár szerinti sorrend: olcsótól drágáig és drágától olcsóig; azonos árnál név szerinti rendezés.", "Vásárláskor az RC levonódik, az ár 1,5-szeresének lefelé kerekített RP-jutalma hozzáadódik.", "Elégtelen egyenleg esetén figyelmeztetés jelenik meg, és a vásárlás megszakad.", "A megvásárolt ruha automatikusan felszerelhető; a tulajdonlás és felszerelés a `luna-wardrobe-v1:<save-key>` localStorage mezőben van."], compact=True)
    add_picture(doc, FIGURES / "luna_outfitok.png", 16.3)
    add_caption(doc, "3. ábra – Classic, Cyberpunk, Lofi, Japanese, Fantasy, Cute és Christmas outfit képei. A Christmas csak outfit; a karácsonyi háttér nincs ábrázolva.")
    add_body(doc, "A dokumentációban a karácsonyi megjelenés outfitként szerepel, mert a ruhakép-készlet külön útvonalon található. A ruhatár jelenleg böngészőhöz kötött; jövőbeli fejlesztési terv az adatbázisba mentés és az eszközök közti szinkron.")

    # 12. Minijátékok
    page("5.4 Minijátékok és jutalmak")
    add_body(doc, "A HTML hat játékpanelt tartalmaz. A játékok a panel lapozógombjaival válthatók; egyes játékok a kapcsolati pontokhoz kötött zárolási rétegen keresztül nyílnak meg. A kód kezdeti üzenete 100 RP-t jelez az első játéknál; a többi játék küszöbét a konfigurációs tömb és a futás közbeni teszt alapján kell véglegesíteni.")
    add_table(doc, ["Játék", "Működés röviden", "Kódban megadott jutalom"], [
        ["Tic-Tac-Toe", "A játékos X, Luna véletlenszerű üres mezőre O-t tesz.", "Játékosgyőzelem: +50 RC."],
        ["Luna Memory Match", "16 kártya, 8 pár; hibás pár visszafordul.", "Teljes párosítás: +80 RC."],
        ["Sushi Tap", "15 mp alatt megjelenő ételre kattintás.", "Találatonként 5 RC."],
        ["Word Scramble", "Összekevert szó megfejtése; kis-/nagybetűtől független.", "Helyes válasz: +60 RC."],
        ["Cookie Catcher", "20 mp alatt a kosárral sütit kell elkapni.", "Fogásonként 5 RC + 2 RP."],
        ["Fortune Cookie", "A süti 10 kattintás után törik fel.", "Véletlen 30–80 RC és 20–50 RP."],
    ], font_size=9.0, widths=[3.1, 7.4, 6.0])
    add_body(doc, "A minijátékok számlálói és eredményei a `SavePetData()` mentési kontextusában szerepelnek. A Tic-Tac-Toe és a Memory egyes resetgombjai 60 másodperces visszaszámlálást kapnak; a Cookie Catcher kódja kivételként nem használ minijáték-cooldownt.")

    # 13. Adatmodell
    page("3.2 Adatmodell és Supabase-táblák")
    add_body(doc, "A mellékelt `supabase_structure.md` négy tábla oszlopneveit és sorrendjét sorolja fel; ez a projekt adatainak és elérhető mezőinek bemutatásához megfelelő leltár. A fájl nem tartalmaz adattípusokat, kulcsokat vagy RLS-szabályokat, ezért a dokumentum ezeket nem találgatja. Ha a tanár részletesebb technikai sémát kér, az adatbázis metaadatai külön exportálhatók.")
    add_table(doc, ["Tábla", "Szerep a projektben", "Példák a leltárból"], [
        ["pet_data", "A közös Luna-állapot és összesített számlálók.", "guild_id, name, raccooin, relationship_points, total_feed, játékstatisztikák."],
        ["activity_log", "Egyedi felhasználói műveletek és előtte/utána állapotok.", "action_type, result, rp_gained, rc_spent, pet_rp_before/after."],
        ["user_guild_data", "Felhasználói aktivitás adott közösségben.", "user_id, guild_id, interaction_count, minijáték eredmények."],
        ["user_global_data", "Felhasználói összesítés több közösségre.", "user_id, interaction_count, rp_given_total, items_bought_total."],
    ], font_size=9.0, widths=[3.3, 6.7, 6.5])
    add_heading(doc, "Adatfolyam", 2)
    add_body(doc, "A kliens `pet_data` rekordot olvas `guild_id` szerint. Ha nincs rekord (PostgREST PGRST116 esetén), a kliens alapértékekkel `/api/save` kérést indít, majd újra lekérdezi az adatot. A Worker mentési végpontja upsertet és `increment_pet_stats` RPC-hívást végez. Az eseménynapló külön táblába kerül, a felhasználói összesítések két további RPC-vel frissülnek.")
    add_body(doc, "A pontos táblakapcsolatok és mezőtípusok véglegesítéséhez az adatbázis SQL-definíciója vagy Supabase Dashboardból exportált séma szükséges. A beadandó mellékletébe az eredeti oszloplista is betehető.")

    # 14. API
    page("5.5 Cloudflare Worker és API-végpontok")
    add_body(doc, "A `worker.js` kiszolgálóoldali adapterként fogad JSON kéréseket. A webes változat szempontjából két POST végpont lényeges. Az OAuth `/api/token` a másik, Discordhoz kötődő projektrész; webes adatfolyamként nem dokumentáljuk.")
    add_table(doc, ["Végpont", "Kérés fő mezői", "Fő művelet / válasz"], [
        ["POST /api/save", "guild_id, név, RC/RP és opcionális statisztika-növekmények.", "Pet rekord upsert; `increment_pet_stats` RPC; siker esetén `{success:true}`."],
        ["POST /api/action", "guild_id, user_id, action_type és jutalom-/állapotmezők.", "activity_log beszúrás; guild és global statisztika RPC-frissítés."],
        ["OPTIONS", "CORS előkérés.", "CORS fejlécű válasz."],
        ["Ismeretlen útvonal", "Bármely más útvonal.", "JSON 404 – `Not found`."],
    ], font_size=8.9, widths=[3.2, 6.6, 6.7])
    add_heading(doc, "Validáció és hibaválaszok", 2)
    add_body(doc, "`/api/save` `guild_id` hiányában 400-as hibát ad. `/api/action` esetén `guild_id`, `user_id` és `action_type` kötelező. Supabase-hiba esetén a Worker továbbadja az érintett HTTP-státuszt és JSON hibát. A kliens mentési függvénye nem sikeres HTTP-válasznál hibát jelez a konzolon; a naplózás nem kritikus műveletként van kezelve.")
    add_body(doc, "A Worker a `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` és a token-cseréhez szükséges Discord környezeti változókat várja. Ezek értékeit ebben a dokumentumban szándékosan nem közöljük; a publikus frontend-kulcs sem kerül ide.")

    # 15. Minőség, biztonság, korlátok
    page("Minőség, hibakezelés és ismert korlátok")
    add_heading(doc, "Hibakezelés", 2)
    add_body(doc, "A karakter nevének tisztítása és az üres név visszaállítása a fő, közvetlenül látható bemeneti szabály. A boltban elégtelen RC esetén figyelmeztetés jelenik meg; nincs pénzlevonás. Worker oldalon a kötelező azonosítók hiányára és ismeretlen útvonalra JSON hiba válasz érkezik. A localStorage hibát a ruhatárkezelés naplózza, és figyelmeztetést jelenít meg.")
    add_heading(doc, "Adatbiztonsági megjegyzések", 2)
    add_body(doc, "A szerveroldali Supabase service key a Worker környezeti változóiból kerül felhasználásra; a titkos értéket nem tesszük a dokumentációba vagy a forráskódba.")
    add_heading(doc, "Ismert korlátok és nyitott kérdések", 2)
    add_bullets(doc, [
        "A webes vendégmód szándékosan közös `default_local_testing` kulcsot használ, így a látogatók ugyanazt a Luna-állapotot használják.",
        "A ruhaállapot jelenleg böngészőhöz kötött localStorage-ban van; a ruhatár adatbázisba mentése jövőbeli fejlesztési terv.",
        "A webes felületen nem található adat-/rekordtörlő funkció.",
        "Bootstrap betöltését a jelenlegi HTML-ben nem találtuk; a kiírás követelményével egyeztetni kell.",
        "A karácsonyi háttér telefonos hibája ismert és jelenleg nem javítandó; a dokumentum nem állítja, hogy ez a háttér mobilon hibátlan.",
        "A 20 dokumentált eset kézzel végrehajtható tesztterv; az automatikus futtató helyi mock API-t használ, és nem igazolja az éles Worker/Supabase integrációt.",
    ], compact=True)
    add_body(doc, "A dokumentáció nem tartalmaz javításokat az alkalmazáskódban, így a fentiek a fejlesztőcsapat és a tanár számára látható egyeztetési pontok.")

    # 16. Kódmagyarázat
    page("5.6 Fontosabb kódrészek és algoritmusok")
    add_heading(doc, "Évszak szerinti téma", 2)
    add_code(doc, "export function getActiveTheme(date = new Date(), override = THEME_OVERRIDE) {\n  if (override && Object.prototype.hasOwnProperty.call(THEMES, override)) {\n    return THEMES[override];\n  }\n  return date.getMonth() === 11 ? THEMES.christmas : THEMES.classic;\n}")
    add_body(doc, "A hónap indexe 11 decembert jelent. Az opcionális override lehetővé teszi a téma kézi kipróbálását; a forrásbeli alapérték `null`, így a naptári logika érvényes.")
    add_heading(doc, "Keresés és rendezés", 2)
    add_code(doc, "filteredShopItems = items.filter(item => fuzzySearch(query, item.name));\n// Az ár szerinti rendezésnél egyező ár esetén a név dönt.")
    add_body(doc, "A kereső a `filteredShopItems` listát újraszűri, a rendező pedig név vagy ár alapján sorba rendezi. Az aktív kategória dönti el, hogy étel- vagy ruhalistán fut a művelet.")
    add_heading(doc, "Mentési útvonal", 2)
    add_code(doc, "const response = await fetch(SAVE_URL, {\n  method: 'POST',\n  headers: { 'Content-Type': 'application/json' },\n  body: JSON.stringify({ guild_id: currentSaveKey, raccooin: Raccooins,\n    relationship_points: RelationshipPoints, name: currentName })\n});\nif (!response.ok) throw new Error('Save failed');")
    add_body(doc, "A részlet a kliens és a Worker közötti mentési mintát szemlélteti, a tényleges payload ennél több statisztikai mezőt tartalmaz. A szerveroldali számlálók RPC-vel növekednek, hogy a párhuzamos frissítések ne egyszerű kliensoldali felülírással történjenek.")

    # 17. Tesztterv
    page("6. Tesztelési terv és végrehajtási állapot")
    add_heading(doc, "Cél és módszer", 2)
    add_body(doc, "A funkcionális teszt célja annak igazolása, hogy a felhasználói műveletek a megfelelő állapotváltozást, visszajelzést és – ahol releváns – mentést eredményezik. A tesztlista 20 különböző esetből áll; a CSV-változatot a `dokumentacio/teszteles/funkcionalis_tesztesetek.csv` tartalmazza.")
    add_heading(doc, "Végrehajtási állapot – fontos", 2)
    add_body(doc, "A tanári útmutató a funkcionális tesztesetek dokumentálását kéri, nem automatikus tesztkódot. A 20 eset kézzel végrehajtható teszttervként is használható. Az opcionális böngészőteszt-futtató a CSV-ben és az alábbi teszttáblákban rögzíti az automatikus futás státuszát; éles adatbázison tesztet ne végezzetek egyeztetés nélkül.")
    add_body(doc, "Az automatikus futtató helyi mock API-val ellenőrzi a webes felületet. A T20 csak a kliens kéréseit figyeli, ezért az éles Worker/Supabase validációt és adatbázis-írást nem igazolja.")
    add_body(doc, "Automatikus böngészőteszt: még nem futott.")
    add_table(doc, ["Mező", "Kitöltési szabály"], [
        ["Előfeltétel", "Böngésző, GitHub Pages vagy lokális webkiszolgáló; a mentést vizsgáló eseteknél hozzáférés a tesztadatokhoz."],
        ["Lépések", "A tesztesetben leírt műveletsort sorrendben végre kell hajtani."],
        ["Elvárt eredmény", "A tesztet végrehajtó személy ellenőrizze a kijelzést és ahol kell, az adatbázist."],
        ["Tényleges eredmény", "Röviden rögzítse, mit tapasztalt; hiba esetén képernyőkép és környezet is szükséges."],
        ["Státusz", "Nem futtatott / Megfelelt / Nem felelt meg / Blokkolt."],
    ], font_size=9.2, widths=[3.7, 12.8])
    add_body(doc, "A tesztkörnyezetet is rögzítsétek: dátum, böngésző/verzió, képernyőméret, használt kezdőállapot, URL és tesztelő neve. A futtatási állapot csak tényleges ellenőrzés után változhat.")

    # 18–19. Tesztesetek
    page("6.1 Funkcionális tesztesetek – 1–10", "Minden eset előkészített; eredmény kitöltendő a végrehajtás után.")
    add_table(doc, ["ID / funkció", "Művelet", "Elvárt eredmény", "Státusz"], [
        [t[0] + " " + t[1], t[2], t[3], "Nem futtatott"] for t in TEST_CASES[:10]
    ], font_size=8.1, widths=[3.1, 4.2, 6.1, 2.1])
    add_heading(doc, "A tényleges eredmény rögzítése", 2)
    add_body(doc, "A táblázat tömör megjelenítése mellett a CSV-ben külön mező marad a tényleges eredménynek. Ha az elvárt eredmény nem teljesül, ne írjátok át az elvárást a tapasztalathoz: jegyezzétek fel a hibát, a pontos lépéseket, böngészőt és képernyőképet, majd a javítás után fussátok le újra.")
    add_body(doc, "A névkezelés és az adatbázis-mentés ellenőrzésénél ne használjatok személyes adatot. A `T20` futtatásához olyan tesztkörnyezet kell, ahol a Worker válasza és a Supabase-adat biztonságosan ellenőrizhető.")

    page("6.2 Funkcionális tesztesetek – 11–20", "A tíz eset lefedi a vásárlást, ruhatárat, mobilnézetet, játékokat és adatmentést.")
    add_table(doc, ["ID / funkció", "Művelet", "Elvárt eredmény", "Státusz"], [
        [t[0] + " " + t[1], t[2], t[3], "Nem futtatott"] for t in TEST_CASES[10:]
    ], font_size=8.1, widths=[3.1, 4.2, 6.1, 2.1])
    add_heading(doc, "Hibák és javítások", 2)
    add_body(doc, "A helyi mock API-val végzett automatikus futás nem helyettesíti a valós Worker/Supabase integráció és a kézi esettől-esetig ellenőrzés dokumentálását. A ténylegesen felmerülő hibáknál írjátok be a tesztazonosítót, a hiba reprodukciós lépéseit, a javítás dátumát és az ismételt teszt eredményét. A követelménybeli hiányokat (Bootstrap, törlési művelet) külön egyeztetési feladatként kezeljétek, ne jelöljétek teszthibának.")

    # 20. Csapatmunka, összegzés, források
    page("7–10. Csapatmunka, összegzés és források")
    add_heading(doc, "Csapatmunka és verziókezelés", 2)
    add_body(doc, "A megadott Trello-tábla és GitHub-repozitórium online együttműködés, feladatkövetés és verziókezelés forrásai. A mellékelt Trello-kép egy pillanatfelvétel, nem bizonyítja önmagában a végleges feladatmegosztást. A csapat egyik tagja a beadás előtt frissítse a táblát, és az alábbi szerepeket valós nevekkel töltse ki.")
    add_table(doc, ["Csapattag", "Tényleges feladatok (kitöltendő)"], [
        ["[1. tanuló neve]", "[Kód / grafika / teszt / dokumentum – csak ami valóban az övé]"],
        ["[2. tanuló neve]", "[Kód / grafika / teszt / dokumentum – csak ami valóban az övé]"],
        ["[3. tanuló neve, ha van]", "[Kód / grafika / teszt / dokumentum – csak ami valóban az övé]"],
    ], font_size=8.8, widths=[4.2, 11.3])
    add_body(doc, "Trello: https://trello.com/b/xMuzRv77   |   GitHub: https://github.com/Dayana3333/Luna-Website")
    add_heading(doc, "Összegzés és továbbfejlesztési lehetőségek", 2)
    add_body(doc, "Elkészült egy karaktergondozásra, boltra, keresésre/rendezésre, ruhákra és hat minijátékra épülő webes felület, valamint a Supabase/Worker mentési és naplózási útvonal. A webes vendégek közös mentési kulcsa szándékos. További fejlesztési terv a ruhatár adatbázisba mentése, valamint – ha a projekt célja később indokolja – a hozzáférhetőség és a tesztautomatizálás fejlesztése.")
    add_heading(doc, "Felhasznált források", 2)
    add_bullets(doc, [
        "Elsődleges: Luna forráskód és élő weboldal – https://github.com/Dayana3333/Luna-Website ; https://dayana3333.github.io/Luna-Website/",
        "Projektanyagok: `worker.js`, `supabase_structure.md`, a webes architektúraábra, `trello.png` és a projekt grafikai assetjei.",
        "Csapatmunka: Trello-tábla – https://trello.com/b/xMuzRv77",
        "Technológiai háttérhivatkozások: MDN Web Docs – https://developer.mozilla.org/ ; Supabase Docs – https://supabase.com/docs ; Cloudflare Workers – https://developers.cloudflare.com/workers/ ; GitHub Pages – https://docs.github.com/pages",
    ], compact=True)
    add_heading(doc, "Beadás előtti rövid ellenőrzőlista", 2)
    add_body(doc, "Pótoljátok a neveket/osztályt és a valós feladatmegosztást; futtassátok le és töltsétek ki a 20 tesztet; készítsetek klasszikus témájú valós képernyőképeket; egyeztessétek a Bootstrap- és törléskövetelményt a tanárral; készítsétek el a tanári kiírásban kért bemutatót és ZIP-et; töltsétek fel a szükséges fájlokat a megadott felületre.")

    doc.core_properties.title = "Luna – virtuális társállat webalkalmazás dokumentációja"
    doc.core_properties.subject = "Mini Vizsgaremek – webalkalmazás dokumentáció"
    doc.core_properties.author = "[CSAPATTAGOK NEVE – kitöltendő]"
    doc.core_properties.keywords = "Luna, webalkalmazás, dokumentáció, tesztelés"
    doc.save(DOCX_PATH)
    print(f"DOCX_CREATED={DOCX_PATH}")
    print(f"TEST_CASES={len(TEST_CASES)}")


if __name__ == "__main__":
    build_document()
