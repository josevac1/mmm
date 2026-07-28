from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[3]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "ci-cd.yml"
OUTPUT = ROOT / "output" / "docx" / "Informe_Reto_3_CI_CD.docx"

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
NAVY = "0B2545"
MUTED = "5F6C7B"
LIGHT_GRAY = "F2F4F7"
LIGHT_BLUE = "E8EEF5"
CALLOUT = "F4F6F9"
GREEN = "197A66"
LIGHT_GREEN = "E7F5F0"
AMBER = "7A5A00"
LIGHT_AMBER = "FFF4D6"
RED = "9B1C1C"
LIGHT_RED = "FCEBEC"
CODE_BG = "101820"
CODE_FG = "EAF1F7"
WHITE = "FFFFFF"
BLACK = "1C2530"
BORDER = "CCD5E0"


def rgb(hex_value):
    return RGBColor.from_string(hex_value)


def set_run_font(run, name="Calibri", size=11, color=BLACK, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr()
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = rgb(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths, indent=120):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent))
    tbl_ind.set(qn("w:type"), "dxa")

    tbl_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        grid.append(grid_col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            set_cell_width(cell, widths[idx])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_paragraph_shading(paragraph, fill):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = p_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        p_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_paragraph_left_border(paragraph, color, size=18, space=8):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    left = p_bdr.find(qn("w:left"))
    if left is None:
        left = OxmlElement("w:left")
        p_bdr.append(left)
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(size))
    left.set(qn("w:space"), str(space))
    left.set(qn("w:color"), color)


def add_page_field(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=9, color=MUTED)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def add_body(doc, text, bold_label=None):
    p = doc.add_paragraph(style="Normal")
    if bold_label and text.startswith(bold_label):
        label = p.add_run(bold_label)
        set_run_font(label, bold=True)
        rest = p.add_run(text[len(bold_label):])
        set_run_font(rest)
    else:
        run = p.add_run(text)
        set_run_font(run)
    return p


def add_callout(doc, label, text, color=BLUE, fill=CALLOUT):
    p = doc.add_paragraph()
    p.style = doc.styles["Callout"]
    set_paragraph_shading(p, fill)
    set_paragraph_left_border(p, color)
    r1 = p.add_run(f"{label}: ")
    set_run_font(r1, size=10.5, color=color, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2, size=10.5, color=BLACK)
    return p


def add_command(doc, command, purpose, consequence, note=None):
    p = doc.add_paragraph(style="Command")
    r = p.add_run(command)
    set_run_font(r, name="Consolas", size=9.5, color=CODE_FG, bold=True)
    set_paragraph_shading(p, CODE_BG)
    p.paragraph_format.keep_with_next = True

    p2 = doc.add_paragraph(style="Normal")
    p2.paragraph_format.left_indent = Inches(0.12)
    r1 = p2.add_run("Función. ")
    set_run_font(r1, bold=True, color=DARK_BLUE)
    r2 = p2.add_run(purpose)
    set_run_font(r2)

    p3 = doc.add_paragraph(style="Normal")
    p3.paragraph_format.left_indent = Inches(0.12)
    r3 = p3.add_run("Si se omite o falla. ")
    set_run_font(r3, bold=True, color=RED)
    r4 = p3.add_run(consequence)
    set_run_font(r4)
    if note:
        p4 = doc.add_paragraph(style="Normal")
        p4.paragraph_format.left_indent = Inches(0.12)
        r5 = p4.add_run("Observación. ")
        set_run_font(r5, bold=True, color=AMBER)
        r6 = p4.add_run(note)
        set_run_font(r6)


def add_code_block(doc, code, font_size=8.2):
    p = doc.add_paragraph(style="CodeBlock")
    for idx, line in enumerate(code.rstrip().splitlines()):
        if idx:
            p.add_run().add_break()
        run = p.add_run(line if line else " ")
        set_run_font(run, name="Consolas", size=font_size, color=CODE_FG)
    set_paragraph_shading(p, CODE_BG)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    return p


def add_recommendation(doc, label, text):
    p = doc.add_paragraph(style="Recommendation")
    r1 = p.add_run(f"{label}. ")
    set_run_font(r1, bold=True, color=DARK_BLUE)
    r2 = p.add_run(text)
    set_run_font(r2)
    return p


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(1)
section.right_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

styles = doc.styles

normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.font.size = Pt(11)
normal.font.color.rgb = rgb(BLACK)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.10

for name, size, color, before, after in [
    ("Heading 1", 16, BLUE, 16, 8),
    ("Heading 2", 13, BLUE, 12, 6),
    ("Heading 3", 12, DARK_BLUE, 8, 4),
]:
    style = styles[name]
    style.font.name = "Calibri"
    style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = rgb(color)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.keep_with_next = True
    style.paragraph_format.keep_together = True

for custom_name, base in [
    ("Callout", "Normal"),
    ("Command", "Normal"),
    ("CodeBlock", "Normal"),
    ("Recommendation", "Normal"),
    ("TableText", "Normal"),
]:
    if custom_name not in styles:
        styles.add_style(custom_name, 1)
    styles[custom_name].base_style = styles[base]

styles["Callout"].paragraph_format.left_indent = Inches(0.12)
styles["Callout"].paragraph_format.right_indent = Inches(0.08)
styles["Callout"].paragraph_format.space_before = Pt(6)
styles["Callout"].paragraph_format.space_after = Pt(8)
styles["Callout"].paragraph_format.line_spacing = 1.10

styles["Command"].paragraph_format.left_indent = Inches(0.12)
styles["Command"].paragraph_format.right_indent = Inches(0.08)
styles["Command"].paragraph_format.space_before = Pt(5)
styles["Command"].paragraph_format.space_after = Pt(3)
styles["Command"].paragraph_format.line_spacing = 1.0

styles["CodeBlock"].paragraph_format.left_indent = Inches(0.08)
styles["CodeBlock"].paragraph_format.right_indent = Inches(0.06)
styles["CodeBlock"].paragraph_format.space_before = Pt(5)
styles["CodeBlock"].paragraph_format.space_after = Pt(8)
styles["CodeBlock"].paragraph_format.line_spacing = 1.0
styles["CodeBlock"].paragraph_format.widow_control = False

styles["Recommendation"].paragraph_format.left_indent = Inches(0.18)
styles["Recommendation"].paragraph_format.first_line_indent = Inches(-0.18)
styles["Recommendation"].paragraph_format.space_after = Pt(6)

styles["TableText"].font.name = "Calibri"
styles["TableText"].font.size = Pt(9.3)
styles["TableText"].paragraph_format.space_before = Pt(0)
styles["TableText"].paragraph_format.space_after = Pt(0)
styles["TableText"].paragraph_format.line_spacing = 1.05

header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
hr = hp.add_run("INFORME TÉCNICO  |  RETO 3 CI/CD")
set_run_font(hr, size=8.5, color=MUTED, bold=True)

footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fr = fp.add_run("Página ")
set_run_font(fr, size=9, color=MUTED)
add_page_field(fp)

doc.core_properties.title = "Informe técnico del Reto 3 - CI/CD"
doc.core_properties.subject = "Control del despliegue mediante pruebas automatizadas"
doc.core_properties.author = "Proyecto app-ejemplo-evaluacion"
doc.core_properties.keywords = "CI/CD, GitHub Actions, Docker, Kubernetes, Node.js"

# Portada y resumen ejecutivo
doc.add_paragraph()
kicker = doc.add_paragraph()
kicker.paragraph_format.space_before = Pt(12)
kicker.paragraph_format.space_after = Pt(5)
kr = kicker.add_run("INFORME TÉCNICO  |  RETO 3")
set_run_font(kr, size=10, color=BLUE, bold=True)

title = doc.add_paragraph()
title.paragraph_format.space_after = Pt(6)
tr = title.add_run("Control del despliegue mediante pruebas en CI/CD")
set_run_font(tr, size=24, color=NAVY, bold=True)

subtitle = doc.add_paragraph()
subtitle.paragraph_format.space_after = Pt(16)
sr = subtitle.add_run(
    "Análisis de comandos, diagnóstico del defecto y workflow corregido para GitHub Actions"
)
set_run_font(sr, size=13, color=MUTED)

for label, value in [
    ("Proyecto", "app-ejemplo-evaluacion"),
    ("Entorno", "Node.js 20, Docker, Minikube, Kubernetes y GitHub Actions"),
    ("Registro de imágenes", "GitHub Container Registry (ghcr.io)"),
    ("Fecha", "28 de julio de 2026"),
    ("Estudiante", "________________________________________"),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    lr = p.add_run(f"{label}: ")
    set_run_font(lr, bold=True, color=DARK_BLUE)
    vr = p.add_run(value)
    set_run_font(vr)

doc.add_paragraph()
add_heading(doc, "Resumen ejecutivo", 1)
add_body(
    doc,
    "El proyecto utiliza una aplicación Node.js empaquetada con Docker y preparada para ejecutarse "
    "en Kubernetes. El Reto 3 evalúa la relación entre los trabajos del pipeline: las pruebas deben "
    "terminar correctamente antes de construir y publicar una imagen de despliegue."
)
add_body(
    doc,
    "El defecto del workflow inicial consiste en que build-test y deploy no tienen una dependencia. "
    "GitHub Actions puede iniciarlos de forma independiente, por lo que deploy podría ejecutarse "
    "aunque npm test falle. La solución es declarar needs: build-test en el job deploy. También se "
    "incluye una condición explícita de éxito para facilitar la lectura del archivo."
)
add_callout(
    doc,
    "Conclusión principal",
    "La línea esencial es needs: build-test. Cuando build-test falla, deploy queda omitido y aparece "
    "como Skipped. Con pruebas aprobadas, el job construye dos etiquetas de imagen y las publica en GHCR.",
    GREEN,
    LIGHT_GREEN,
)

# Introducción y alcance
doc.add_page_break()
add_heading(doc, "1. Introducción", 1)
add_body(
    doc,
    "La automatización de integración y entrega continua reduce errores al ejecutar siempre el mismo "
    "proceso de instalación, pruebas, construcción y publicación. En este proyecto, GitHub Actions "
    "ejecuta npm ci y npm test en un runner Ubuntu; si el resultado es satisfactorio, Docker construye "
    "la imagen y la publica en GitHub Container Registry."
)

add_heading(doc, "2. Objetivo y alcance", 1)
add_body(
    doc,
    "El objetivo es documentar los comandos usados en la aplicación, explicar el defecto del Reto 3 y "
    "presentar el archivo ci-cd.yml final que condiciona deploy al resultado de build-test."
)
add_body(
    doc,
    "El alcance del workflow actualizado termina con la publicación de las etiquetas asociadas al SHA "
    "del commit y a latest. Aunque el job se llama deploy, esta versión no ejecuta kubectl ni modifica "
    "un clúster Kubernetes. La actualización del Deployment permanece como una operación manual o como "
    "una ampliación futura del pipeline."
)
add_callout(
    doc,
    "Alcance técnico",
    "Publicar una imagen en GHCR y desplegarla en Kubernetes son operaciones distintas. El YAML requerido "
    "corrige la dependencia del pipeline y publica la imagen; para un despliegue real en Kubernetes se "
    "deben configurar credenciales del clúster y añadir kubectl set image.",
    AMBER,
    LIGHT_AMBER,
)

add_heading(doc, "3. Flujo general del proyecto", 1)
for label, text in [
    ("Preparación local", "Instalar dependencias y ejecutar las pruebas de Node.js."),
    ("Construcción", "Crear la imagen Docker desde el Dockerfile."),
    ("Validación local", "Ejecutar el contenedor y comprobar que responde en el puerto 8080."),
    ("Kubernetes local", "Iniciar Minikube, cargar la imagen, aplicar manifiestos y revisar pods."),
    ("CI/CD", "Enviar cambios a main para ejecutar pruebas y publicar la imagen en GHCR."),
]:
    add_recommendation(doc, label, text)

# Análisis de comandos
doc.add_page_break()
add_heading(doc, "4. Análisis de los comandos utilizados", 1)
add_body(
    doc,
    "Los comandos se organizan por etapa. Para cada uno se describe su función y el efecto de omitirlo "
    "o ejecutarlo de manera incorrecta."
)

add_heading(doc, "4.1 Node.js y pruebas", 2)
add_command(
    doc,
    "npm install",
    "Instala las dependencias declaradas en package.json y crea o actualiza package-lock.json.",
    "La aplicación puede quedar sin librerías necesarias. Además, npm ci fallará si el lockfile no existe "
    "o no coincide con package.json.",
    "En CI se recomienda npm ci porque realiza una instalación reproducible basada en package-lock.json.",
)
add_command(
    doc,
    "npm test",
    "Ejecuta las pruebas automáticas definidas en package.json mediante node --test.",
    "No se comprueba que los cambios mantengan el comportamiento esperado y se pueden publicar errores.",
    "Este es el comando que determina si build-test termina con éxito o con fallo.",
)
add_command(
    doc,
    "npm start",
    "Inicia el servidor Node.js definido en server.js.",
    "No se puede verificar localmente que la aplicación arranque y responda en el puerto configurado.",
)

add_heading(doc, "4.2 Construcción y validación con Docker", 2)
add_command(
    doc,
    "docker build -t web:1.0.0 .",
    "Construye una imagen llamada web con la etiqueta 1.0.0 usando el Dockerfile del directorio actual.",
    "No existirá una imagen lista para ejecutar o cargar en Minikube.",
)
add_command(
    doc,
    "docker run -d --name holis2 -p 8080:8080 web:1.0.0",
    "Crea un contenedor en segundo plano, asigna el nombre holis2 y publica el puerto 8080.",
    "Se omite la validación de arranque de la imagen antes de usarla en Kubernetes.",
    "El nombre holis2 es identificador local y puede cambiarse, siempre que no exista otro contenedor con el mismo nombre.",
)

doc.add_page_break()
add_heading(doc, "4.3 Minikube y Kubernetes", 2)
add_command(
    doc,
    "minikube start -p exam --driver=docker",
    "Crea o inicia el perfil de Minikube exam usando Docker como driver.",
    "kubectl no tendrá un clúster local disponible para aplicar los manifiestos.",
)
add_command(
    doc,
    "minikube -p exam image load web:1.0.0",
    "Copia la imagen Docker local al entorno de nodos del perfil exam.",
    "Los pods pueden quedar en ImagePullBackOff o ErrImagePull porque el clúster no encontrará la imagen.",
    "Este paso corresponde al flujo local. En CI, la imagen se publica en GHCR en lugar de cargarse directamente.",
)
add_command(
    doc,
    r"kubectl apply -f .\k8s\\",
    "Crea o actualiza los recursos definidos en los manifiestos del directorio k8s.",
    "El Deployment y el Service no se crean ni reciben los cambios del repositorio.",
)
add_command(
    doc,
    "kubectl get pods",
    "Muestra los pods y su estado actual, por ejemplo Running, Pending o ImagePullBackOff.",
    "No se dispone de una comprobación rápida del estado del despliegue.",
)
add_command(
    doc,
    "kubectl describe pod <nombre>",
    "Presenta configuración, estado, condiciones y eventos detallados de un pod.",
    "Resulta más difícil determinar la causa de un fallo de imagen, programación o arranque.",
)

add_heading(doc, "4.4 Git y actualización de la imagen", 2)
add_command(
    doc,
    "git push -u origin main",
    "Envía la rama main al repositorio remoto y establece origin/main como upstream.",
    "Los cambios no llegan a GitHub y el evento push no puede iniciar el workflow.",
)
add_command(
    doc,
    "kubectl set image deployment/web-deployment web=...",
    "Actualiza la imagen del contenedor web dentro del Deployment web-deployment.",
    "El Deployment puede continuar usando una versión anterior aunque ya exista una imagen nueva.",
    "Este comando no forma parte del nuevo ci-cd.yml compartido; debe ejecutarse manualmente o añadirse al pipeline con acceso al clúster.",
)

# Diagnóstico del reto
doc.add_page_break()
add_heading(doc, "5. Diagnóstico del Reto 3", 1)
add_heading(doc, "5.1 Defecto del pipeline inicial", 2)
add_body(
    doc,
    "En el workflow inicial, deploy no declara una dependencia respecto de build-test. Ambos jobs usan "
    "runners distintos y pueden comenzar sin esperar el resultado del otro. Si npm test falla, GitHub "
    "Actions no tiene ninguna instrucción que impida construir y publicar la imagen."
)
add_code_block(
    doc,
    """  deploy:
    runs-on: ubuntu-latest

    permissions:
      contents: read
      packages: write""",
    9,
)
add_callout(
    doc,
    "Riesgo",
    "Una imagen asociada a un commit con pruebas fallidas podría publicarse con las etiquetas del SHA y latest. "
    "Esto debilita la confianza en el registro y puede propagar una versión defectuosa.",
    RED,
    LIGHT_RED,
)

add_heading(doc, "5.2 Corrección necesaria", 2)
add_body(
    doc,
    "La propiedad needs define que deploy depende de build-test. GitHub Actions solo permite continuar "
    "cuando el job requerido concluye correctamente. La condición if refuerza la intención y hace visible "
    "en el código que el resultado debe ser success."
)
add_code_block(
    doc,
    """  deploy:
    needs: build-test
    if: ${{ needs.build-test.result == 'success' }}
    runs-on: ubuntu-latest""",
    9,
)

comparison = doc.add_table(rows=1, cols=3)
comparison.style = "Table Grid"
set_table_geometry(comparison, [1900, 3730, 3730])
headers = ["Aspecto", "Pipeline inicial", "Pipeline corregido"]
for idx, text in enumerate(headers):
    cell = comparison.rows[0].cells[idx]
    set_cell_shading(cell, LIGHT_GRAY)
    p = cell.paragraphs[0]
    p.style = styles["TableText"]
    r = p.add_run(text)
    set_run_font(r, size=9.3, color=NAVY, bold=True)
repeat_table_header(comparison.rows[0])
for values in [
    ("Relación", "Jobs independientes", "deploy depende de build-test"),
    ("Fallo de pruebas", "deploy puede ejecutarse", "deploy queda Skipped"),
    ("Imagen publicada", "Puede incluir código no validado", "Solo se publica con pruebas aprobadas"),
]:
    row = comparison.add_row()
    for idx, value in enumerate(values):
        p = row.cells[idx].paragraphs[0]
        p.style = styles["TableText"]
        r = p.add_run(value)
        set_run_font(r, size=9.3, color=BLACK, bold=(idx == 0))
set_table_geometry(comparison, [1900, 3730, 3730])

# YAML final
doc.add_page_break()
add_heading(doc, "6. Archivo ci-cd.yml final requerido", 1)
add_body(
    doc,
    "El siguiente contenido corresponde a la versión final corregida. Debe guardarse en "
    ".github/workflows/ci-cd.yml."
)
workflow_text = WORKFLOW_PATH.read_text(encoding="utf-8")
add_code_block(doc, workflow_text, 7.6)

add_heading(doc, "6.1 Explicación del workflow", 2)
for label, text in [
    ("Evento push", "El pipeline se inicia al enviar cambios a la rama main."),
    ("Variables globales", "REGISTRY apunta a ghcr.io e IMAGE_NAME reutiliza el nombre del repositorio."),
    ("Job build-test", "Descarga el código, configura Node.js 20, instala con npm ci y ejecuta npm test."),
    ("Dependencia crítica", "needs: build-test impide que deploy se ejecute cuando las pruebas fallan."),
    ("Permisos", "packages: write permite publicar imágenes mediante el GITHUB_TOKEN automático."),
    ("Etiquetas", "La imagen se publica con el SHA del commit y también con latest."),
]:
    add_recommendation(doc, label, text)

# Evidencias
doc.add_page_break()
add_heading(doc, "7. Plan de evidencias del Reto 3", 1)
add_body(
    doc,
    "La demostración requiere conservar temporalmente el defecto, provocar un fallo controlado, aplicar "
    "la corrección y finalizar con una ejecución satisfactoria."
)

evidence = doc.add_table(rows=1, cols=4)
evidence.style = "Table Grid"
set_table_geometry(evidence, [650, 2700, 3310, 2700])
for idx, text in enumerate(["N.º", "Evidencia", "Acción", "Resultado visible"]):
    cell = evidence.rows[0].cells[idx]
    set_cell_shading(cell, LIGHT_BLUE)
    p = cell.paragraphs[0]
    p.style = styles["TableText"]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_run_font(r, size=9.1, color=NAVY, bold=True)
repeat_table_header(evidence.rows[0])

evidence_rows = [
    ("1", "Pipeline inicial", "Ejecutar el YAML sin needs.", "Jobs independientes."),
    ("2", "Fallo intencional", "Cambiar temporalmente el valor esperado de 200 a 500.", "npm test en rojo."),
    ("3", "Defecto demostrado", "Revisar la misma ejecución.", "deploy comenzó a ejecutarse."),
    ("4", "Workflow corregido", "Agregar needs e if.", "Código corregido visible."),
    ("5", "Fallo controlado", "Mantener la prueba rota y hacer push.", "deploy aparece Skipped."),
    ("6", "Ejecución final", "Restaurar la prueba a 200 y hacer push.", "Ambos jobs en verde."),
]
for values in evidence_rows:
    row = evidence.add_row()
    for idx, value in enumerate(values):
        p = row.cells[idx].paragraphs[0]
        p.style = styles["TableText"]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(value)
        set_run_font(r, size=8.9, color=BLACK, bold=(idx == 0))
set_table_geometry(evidence, [650, 2700, 3310, 2700])

add_heading(doc, "7.1 Contenido mínimo de las capturas", 2)
for label, text in [
    ("Identificación", "Nombre del workflow ci-cd y mensaje o SHA del commit."),
    ("Estados", "Nombres de los jobs y sus indicadores verde, rojo o Skipped."),
    ("Prueba técnica", "Log de npm test para el fallo intencional y diagrama del workflow para la dependencia."),
    ("Seguridad", "No mostrar GITHUB_TOKEN, kubeconfig ni otros secretos."),
]:
    add_recommendation(doc, label, text)

# Conclusiones
add_heading(doc, "8. Conclusiones y recomendaciones", 1)
add_body(
    doc,
    "La ejecución de pruebas antes de publicar una imagen es un control básico de calidad. La corrección "
    "del Reto 3 no requiere cambiar los comandos de npm ni Docker; requiere declarar correctamente la "
    "dependencia entre los jobs."
)
add_recommendation(
    doc,
    "Mantener needs",
    "No eliminar needs: build-test del job deploy. Es la condición que evita publicar imágenes de commits con pruebas fallidas.",
)
add_recommendation(
    doc,
    "Usar etiquetas inmutables",
    "Conservar la etiqueta basada en github.sha para identificar exactamente qué commit produjo cada imagen.",
)
add_recommendation(
    doc,
    "Tratar latest como referencia móvil",
    "latest facilita pruebas, pero no sustituye la trazabilidad proporcionada por el SHA.",
)
add_recommendation(
    doc,
    "Separar publicación y despliegue",
    "Si se incorpora Kubernetes al workflow, configurar credenciales seguras y añadir la actualización del Deployment después del push.",
)
add_recommendation(
    doc,
    "Revisar evidencias",
    "Verificar que la ejecución con pruebas fallidas muestre deploy como Skipped y que la ejecución final muestre ambos jobs en verde.",
)

add_callout(
    doc,
    "Resultado del informe",
    "El workflow final incluido en este documento coincide con la versión solicitada y añade la dependencia "
    "necesaria para que el job deploy solo publique imágenes cuando las pruebas concluyen correctamente.",
    GREEN,
    LIGHT_GREEN,
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT)
print(OUTPUT)
