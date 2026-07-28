from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Image,
    KeepInFrame,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.utils import ImageReader


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "Guia_Reto_3_CI_CD.pdf"
WORKFLOW = ROOT / ".github" / "workflows" / "ci-cd.yml"
REFERENCE_IMAGE = Path(
    r"C:\Users\Fr4nk\Downloads\WhatsApp Image 2026-07-27 at 10.02.24 PM.jpeg"
)

NAVY = colors.HexColor("#132238")
BLUE = colors.HexColor("#1769E0")
LIGHT_BLUE = colors.HexColor("#EAF2FF")
CYAN = colors.HexColor("#DDF6F4")
GREEN = colors.HexColor("#138A72")
LIGHT_GREEN = colors.HexColor("#E5F6EF")
RED = colors.HexColor("#C83E4D")
LIGHT_RED = colors.HexColor("#FCEBED")
AMBER = colors.HexColor("#AD6A00")
LIGHT_AMBER = colors.HexColor("#FFF3D6")
INK = colors.HexColor("#1C2530")
MUTED = colors.HexColor("#5F6C7B")
LINE = colors.HexColor("#D6DEE8")
CODE_BG = colors.HexColor("#101820")
CODE_FG = colors.HexColor("#EAF1F7")
PAPER = colors.white


pdfmetrics.registerFont(TTFont("SegoeUI", r"C:\Windows\Fonts\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("SegoeUI-Semibold", r"C:\Windows\Fonts\seguisb.ttf"))
pdfmetrics.registerFont(TTFont("Consolas", r"C:\Windows\Fonts\consola.ttf"))


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="GuideTitle",
        fontName="SegoeUI-Semibold",
        fontSize=27,
        leading=32,
        textColor=NAVY,
        alignment=TA_LEFT,
        spaceAfter=8,
    )
)
styles.add(
    ParagraphStyle(
        name="GuideSubtitle",
        fontName="SegoeUI",
        fontSize=12.5,
        leading=18,
        textColor=MUTED,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="Section",
        fontName="SegoeUI-Semibold",
        fontSize=19,
        leading=24,
        textColor=NAVY,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="Subsection",
        fontName="SegoeUI-Semibold",
        fontSize=12.5,
        leading=16,
        textColor=NAVY,
        spaceBefore=7,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyGuide",
        fontName="SegoeUI",
        fontSize=9.4,
        leading=14,
        textColor=INK,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="Small",
        fontName="SegoeUI",
        fontSize=8,
        leading=11,
        textColor=MUTED,
    )
)
styles.add(
    ParagraphStyle(
        name="CardTitle",
        fontName="SegoeUI-Semibold",
        fontSize=11,
        leading=14,
        textColor=NAVY,
        spaceAfter=4,
    )
)
styles.add(
    ParagraphStyle(
        name="CardBody",
        fontName="SegoeUI",
        fontSize=8.7,
        leading=12.5,
        textColor=INK,
        spaceAfter=4,
    )
)
styles.add(
    ParagraphStyle(
        name="Badge",
        fontName="SegoeUI-Semibold",
        fontSize=7.5,
        leading=9,
        alignment=TA_CENTER,
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeader",
        fontName="SegoeUI-Semibold",
        fontSize=8.7,
        leading=11,
        textColor=colors.white,
    )
)
styles.add(
    ParagraphStyle(
        name="GuideCode",
        fontName="Consolas",
        fontSize=7.2,
        leading=9.2,
        textColor=CODE_FG,
    )
)
styles.add(
    ParagraphStyle(
        name="CodeSmall",
        fontName="Consolas",
        fontSize=5.7,
        leading=7.05,
        textColor=CODE_FG,
    )
)
styles.add(
    ParagraphStyle(
        name="Callout",
        fontName="SegoeUI",
        fontSize=9,
        leading=13,
        textColor=INK,
    )
)


class PipelineDiagram(Flowable):
    def __init__(self, width=490, height=135):
        super().__init__()
        self.width = width
        self.height = height

    def draw_box(self, canvas, x, y, w, h, fill, title, subtitle):
        canvas.setFillColor(fill)
        canvas.setStrokeColor(colors.white)
        canvas.roundRect(x, y, w, h, 8, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("SegoeUI-Semibold", 10)
        title_y = y + h - 19 if h >= 44 else y + 20
        subtitle_y = y + 13 if h >= 44 else y + 7
        canvas.drawCentredString(x + w / 2, title_y, title)
        canvas.setFont("SegoeUI", 7.5)
        canvas.drawCentredString(x + w / 2, subtitle_y, subtitle)

    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor("#F5F8FC"))
        c.roundRect(0, 0, self.width, self.height, 12, fill=1, stroke=0)

        self.draw_box(c, 18, 70, 145, 48, BLUE, "build-test", "npm ci + npm test")
        self.draw_box(c, 327, 70, 145, 48, GREEN, "deploy", "Docker + Kubernetes")
        self.draw_box(c, 327, 12, 145, 36, MUTED, "Skipped", "si las pruebas fallan")

        c.setStrokeColor(NAVY)
        c.setLineWidth(2)
        c.line(163, 94, 318, 94)
        c.line(312, 89, 318, 94)
        c.line(312, 99, 318, 94)
        c.setFont("SegoeUI-Semibold", 8)
        c.setFillColor(GREEN)
        c.drawCentredString(240, 102, "success")

        c.setStrokeColor(RED)
        c.line(240, 87, 240, 30)
        c.line(240, 30, 318, 30)
        c.line(312, 25, 318, 30)
        c.line(312, 35, 318, 30)
        c.setFillColor(RED)
        c.drawString(246, 48, "failure")


def header_footer(canvas, doc):
    canvas.saveState()
    page = canvas.getPageNumber()
    if page > 1:
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.6)
        canvas.line(doc.leftMargin, A4[1] - 24 * mm, A4[0] - doc.rightMargin, A4[1] - 24 * mm)
        canvas.setFont("SegoeUI-Semibold", 8)
        canvas.setFillColor(NAVY)
        canvas.drawString(doc.leftMargin, A4[1] - 19 * mm, "RETO 3  |  CI/CD CON DESPLIEGUE CONDICIONADO")
    canvas.setFont("SegoeUI", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, 12 * mm, "Guía práctica de evidencias")
    canvas.drawRightString(A4[0] - doc.rightMargin, 12 * mm, f"Página {page}")
    canvas.restoreState()


def code_block(text, small=False, max_height=None):
    style = styles["CodeSmall"] if small else styles["GuideCode"]
    # ">" is safe in paragraph text and should remain readable in shell redirects.
    safe_text = text.rstrip().replace("&", "&amp;").replace("<", "&lt;")
    content = Preformatted(safe_text, style)
    items = [content]
    if max_height:
        items = [KeepInFrame(485, max_height, [content], mode="shrink")]
    table = Table([items], colWidths=[485])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, CODE_BG),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def callout(title, text, color=BLUE, background=LIGHT_BLUE):
    title_p = Paragraph(f"<b>{escape(title)}</b>", styles["Callout"])
    text_p = Paragraph(text, styles["Callout"])
    table = Table([[title_p, text_p]], colWidths=[102, 383])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), background),
                ("BOX", (0, 0), (-1, -1), 0.7, color),
                ("LINEBEFORE", (0, 0), (0, -1), 4, color),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return table


def evidence_card(number, title, action, capture, expected, expected_color):
    badge = Table(
        [[Paragraph(f"EVIDENCIA {number}", styles["Badge"])]],
        colWidths=[72],
        rowHeights=[17],
    )
    badge.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BLUE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    contents = [
        badge,
        Spacer(1, 5),
        Paragraph(title, styles["CardTitle"]),
        Paragraph(f"<b>Acción:</b> {action}", styles["CardBody"]),
        Paragraph(f"<b>Captura:</b> {capture}", styles["CardBody"]),
        Paragraph(
            f'<font color="{expected_color.hexval()}"><b>Resultado esperado:</b> {expected}</font>',
            styles["CardBody"],
        ),
    ]
    table = Table([[contents]], colWidths=[485])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFD")),
                ("BOX", (0, 0), (-1, -1), 0.8, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([table, Spacer(1, 8)])


def bullet(text):
    return Paragraph(f"- {text}", styles["BodyGuide"])


def add_page_title(story, number, title, subtitle=None):
    story.append(Paragraph(f"{number}. {title}", styles["Section"]))
    if subtitle:
        story.append(Paragraph(subtitle, styles["GuideSubtitle"]))


workflow_text = WORKFLOW.read_text(encoding="utf-8")

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=29 * mm,
    bottomMargin=20 * mm,
    title="Guía Reto 3 - CI/CD con despliegue condicionado",
    author="Guía preparada para app-ejemplo-evaluacion",
    subject="GitHub Actions, Docker y Kubernetes",
)

story = []

# Portada
story.append(Spacer(1, 10 * mm))
story.append(
    Table(
        [["GUÍA PRÁCTICA  |  RETO 3"]],
        colWidths=[180],
        rowHeights=[22],
        style=TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BLUE),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "SegoeUI-Semibold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        ),
    )
)
story.append(Spacer(1, 8 * mm))
story.append(Paragraph("CI/CD: despliegue condicionado por las pruebas", styles["GuideTitle"]))
story.append(
    Paragraph(
        "Cómo crear el workflow, reproducir el defecto, aplicar la corrección y obtener las seis capturas obligatorias.",
        styles["GuideSubtitle"],
    )
)
story.append(Spacer(1, 4 * mm))
story.append(
    callout(
        "Resultado final",
        "El job <b>deploy</b> solo se ejecutará cuando <b>build-test</b> termine correctamente. "
        "Si una prueba falla, GitHub Actions marcará el despliegue como <b>Skipped</b>.",
        GREEN,
        LIGHT_GREEN,
    )
)
story.append(Spacer(1, 8 * mm))

if REFERENCE_IMAGE.exists():
    image_reader = ImageReader(str(REFERENCE_IMAGE))
    iw, ih = image_reader.getSize()
    target_w = 165 * mm
    target_h = target_w * ih / iw
    reference = Image(str(REFERENCE_IMAGE), width=target_w, height=target_h)
    reference.hAlign = "CENTER"
    story.append(reference)
    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            "Enunciado de referencia proporcionado para el reto.",
            ParagraphStyle(
                "Caption",
                parent=styles["Small"],
                alignment=TA_CENTER,
                textColor=MUTED,
            ),
        )
    )

story.append(Spacer(1, 9 * mm))
story.append(
    Paragraph(
        "<b>Proyecto:</b> app-ejemplo-evaluacion<br/>"
        "<b>Workflow:</b> .github/workflows/ci-cd.yml<br/>"
        "<b>Plataformas:</b> GitHub Actions, GitHub Container Registry y Kubernetes",
        styles["BodyGuide"],
    )
)

# Concepto y estructura
story.append(PageBreak())
add_page_title(
    story,
    "1",
    "Qué se está corrigiendo",
    "El problema no está en npm ni en Docker: está en la relación entre los jobs del pipeline.",
)
story.append(PipelineDiagram())
story.append(Spacer(1, 7 * mm))
story.append(Paragraph("La línea crítica", styles["Subsection"]))
story.append(
    code_block(
        """deploy:
  needs: build-test
  if: ${{ needs.build-test.result == 'success' }}"""
    )
)
story.append(Spacer(1, 5 * mm))
story.append(
    callout(
        "Por qué funciona",
        "<b>needs: build-test</b> obliga a deploy a esperar. Si build-test falla, la dependencia "
        "no se cumple y deploy queda omitido. La condición <b>if</b> hace explícita la intención.",
    )
)
story.append(Spacer(1, 6 * mm))
story.append(Paragraph("Estructura necesaria", styles["Subsection"]))
story.append(
    code_block(
        """app-ejemplo-evaluacion/
|-- .github/
|   `-- workflows/
|       `-- ci-cd.yml
|-- k8s/
|   |-- deployments.yaml
|   `-- service.yaml
|-- test/
|   `-- server.test.js
|-- Dockerfile
|-- package.json
`-- server.js"""
    )
)
story.append(Spacer(1, 5 * mm))
story.append(
    Paragraph(
        "El archivo ya fue creado en la ruta correcta del proyecto. GitHub solo reconoce workflows "
        "guardados dentro de <b>.github/workflows/</b> y con extensión <b>.yml</b> o <b>.yaml</b>.",
        styles["BodyGuide"],
    )
)

# YAML completo
story.append(PageBreak())
add_page_title(
    story,
    "2",
    "Workflow completo",
    "Contenido final de .github/workflows/ci-cd.yml. Esta es la versión que debe quedar entregada.",
)
story.append(code_block(workflow_text, small=True, max_height=615))
story.append(Spacer(1, 4 * mm))
story.append(
    Paragraph(
        "Puntos clave: checkout en ambos jobs; Node.js 20; npm ci; npm test; publicación en ghcr.io; "
        "configuración de kubectl; aplicación de manifiestos; actualización y verificación del Deployment.",
        styles["Small"],
    )
)

# Preparación
story.append(PageBreak())
add_page_title(
    story,
    "3",
    "Preparar GitHub y Kubernetes",
    "Complete esta página antes de intentar obtener la ejecución final en verde.",
)
story.append(Paragraph("3.1 Crear el repositorio", styles["Subsection"]))
story.append(
    Paragraph(
        "La carpeta local todavía no está inicializada como repositorio Git. Cree en GitHub un repositorio "
        "vacío llamado <b>app-ejemplo-evaluacion</b>, sin README ni .gitignore. Después ejecute:",
        styles["BodyGuide"],
    )
)
story.append(
    code_block(
        """git init
git branch -M main
git add .
git commit -m "Configurar aplicacion y pipeline CI/CD"
git remote add origin https://github.com/TU_USUARIO/app-ejemplo-evaluacion.git
git push -u origin main"""
    )
)
story.append(Paragraph("3.2 Crear el secreto KUBE_CONFIG_B64", styles["Subsection"]))
story.append(
    Paragraph(
        "En PowerShell, copie el kubeconfig codificado en Base64. El comando copia el resultado al portapapeles:",
        styles["BodyGuide"],
    )
)
story.append(
    code_block(
        """[Convert]::ToBase64String(
  [IO.File]::ReadAllBytes("$HOME\\.kube\\config")
) | Set-Clipboard"""
    )
)
story.append(Spacer(1, 3 * mm))
for item in [
    "Abra el repositorio en GitHub.",
    "Entre en Settings > Secrets and variables > Actions.",
    "Seleccione New repository secret.",
    "Nombre: KUBE_CONFIG_B64.",
    "Pegue el valor y guarde. Nunca incluya este valor en una captura.",
]:
    story.append(bullet(item))
story.append(
    callout(
        "Atención",
        "Un Minikube o Docker Desktop local normalmente no es accesible desde <b>ubuntu-latest</b>. "
        "Necesita un clúster con endpoint alcanzable desde el runner de GitHub. Si la imagen de GHCR "
        "es privada, haga público el paquete para esta práctica o configure un imagePullSecret.",
        AMBER,
        LIGHT_AMBER,
    )
)
story.append(Spacer(1, 5 * mm))
story.append(Paragraph("3.3 Comprobar la primera ejecución", styles["Subsection"]))
story.append(
    Paragraph(
        "Abra <b>Actions > ci-cd</b>. Un push a main inicia el workflow automáticamente. También puede "
        "usar <b>Run workflow</b>. Antes de seguir, confirme que GitHub muestra los jobs "
        "<b>Construccion y pruebas</b> y <b>Construccion de imagen y despliegue</b>.",
        styles["BodyGuide"],
    )
)

# Evidencias 1-3
story.append(PageBreak())
add_page_title(
    story,
    "4",
    "Evidencias 1 a 3: demostrar el defecto",
    "Primero se reproduce intencionalmente el comportamiento incorrecto del pipeline inicial.",
)
story.append(
    evidence_card(
        1,
        "Pipeline inicial",
        "Quite temporalmente de deploy las líneas <b>needs</b> e <b>if</b>. Haga commit y push.",
        "La página de la ejecución en Actions, con los dos jobs visibles en el diagrama.",
        "Los jobs aparecen independientes, sin una flecha de dependencia.",
        BLUE,
    )
)
story.append(
    code_block(
        """git add .github/workflows/ci-cd.yml
git commit -m "Agregar pipeline inicial sin dependencia"
git push"""
    )
)
story.append(Spacer(1, 6 * mm))
story.append(
    evidence_card(
        2,
        "Prueba fallida intencionalmente",
        "En test/server.test.js cambie temporalmente el valor esperado de <b>200</b> a <b>500</b>.",
        "El log del paso Ejecutar pruebas, mostrando la comparación fallida entre 200 y 500.",
        "Construccion y pruebas termina en rojo.",
        RED,
    )
)
story.append(
    code_block(
        """// Valor correcto:
assert.strictEqual(response.status, 200);

// Valor temporal para provocar el fallo:
assert.strictEqual(response.status, 500);

git add test/server.test.js
git commit -m "Provocar falla intencional para demostrar el defecto"
git push"""
    )
)
story.append(Spacer(1, 6 * mm))
story.append(
    evidence_card(
        3,
        "Comportamiento defectuoso",
        "Abra la misma ejecución de la evidencia 2 y vuelva al resumen del workflow.",
        "El diagrama completo con pruebas fallidas y el job de despliegue iniciado.",
        "Deploy no aparece como Skipped; se ejecutó aunque las pruebas fallaron.",
        RED,
    )
)
story.append(
    callout(
        "Qué demuestra",
        "Aunque deploy termine rojo por otra causa, el defecto ya quedó demostrado si el job comenzó. "
        "Sin needs, GitHub trata ambos jobs como independientes.",
        RED,
        LIGHT_RED,
    )
)

# Evidencias 4-6
story.append(PageBreak())
add_page_title(
    story,
    "5",
    "Evidencias 4 a 6: aplicar y verificar la corrección",
    "Mantenga la prueba rota mientras corrige el workflow; después restáurela para la ejecución final.",
)
story.append(
    evidence_card(
        4,
        "Workflow corregido",
        "Restaure needs e if en deploy, pero todavía no repare la prueba que espera 500.",
        "El archivo ci-cd.yml abierto en GitHub, mostrando el bloque deploy y needs: build-test.",
        "El código deja visible la dependencia entre jobs.",
        GREEN,
    )
)
story.append(
    code_block(
        """deploy:
  name: Construccion de imagen y despliegue
  needs: build-test
  if: ${{ needs.build-test.result == 'success' }}

git add .github/workflows/ci-cd.yml
git commit -m "Condicionar despliegue al resultado de las pruebas"
git push"""
    )
)
story.append(Spacer(1, 6 * mm))
story.append(
    evidence_card(
        5,
        "Pruebas fallidas y despliegue omitido",
        "Abra la ejecución causada por la corrección mientras la prueba todavía espera 500.",
        "El diagrama mostrando build-test rojo, deploy gris y la relación entre ambos jobs.",
        "Deploy aparece como Skipped. Esta es la prueba principal de la solución.",
        GREEN,
    )
)
story.append(Spacer(1, 4 * mm))
story.append(
    evidence_card(
        6,
        "Ejecución final exitosa",
        "Restaure la prueba a 200, haga commit y push.",
        "El diagrama final con ambos jobs verdes; adicionalmente, el log del rollout exitoso.",
        "Pruebas aprobadas, imagen publicada y despliegue ejecutado.",
        GREEN,
    )
)
story.append(
    code_block(
        """assert.strictEqual(response.status, 200);

git add test/server.test.js
git commit -m "Restaurar prueba y completar pipeline exitoso"
git push"""
    )
)

# Checklist y problemas
story.append(PageBreak())
add_page_title(
    story,
    "6",
    "Checklist de entrega y solución de problemas",
    "Use esta página como revisión final antes de enviar las evidencias.",
)
check_rows = [
    [
        Paragraph("#", styles["TableHeader"]),
        Paragraph("Captura obligatoria", styles["TableHeader"]),
        Paragraph("Estado que debe verse", styles["TableHeader"]),
    ],
    ["1", Paragraph("Pipeline inicial", styles["CardBody"]), Paragraph("Dos jobs independientes", styles["CardBody"])],
    ["2", Paragraph("Prueba fallida provocada", styles["CardBody"]), Paragraph("build-test rojo", styles["CardBody"])],
    ["3", Paragraph("Defecto del pipeline inicial", styles["CardBody"]), Paragraph("deploy se ejecutó", styles["CardBody"])],
    ["4", Paragraph("Workflow corregido", styles["CardBody"]), Paragraph("needs: build-test visible", styles["CardBody"])],
    ["5", Paragraph("Fallo con workflow corregido", styles["CardBody"]), Paragraph("deploy gris / Skipped", styles["CardBody"])],
    ["6", Paragraph("Ejecución final", styles["CardBody"]), Paragraph("ambos jobs verdes", styles["CardBody"])],
]
check_table = Table(check_rows, colWidths=[25, 285, 175], repeatRows=1)
check_table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, LINE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8FC")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]
    )
)
story.append(check_table)
story.append(Spacer(1, 7 * mm))
story.append(Paragraph("Si algo falla", styles["Subsection"]))
problems = [
    ("El workflow no aparece", "Confirme la ruta .github/workflows/ci-cd.yml y que el archivo fue enviado a main."),
    ("npm ci falla", "Confirme que package-lock.json está incluido en el commit."),
    ("docker push muestra denied", "Revise permissions: packages: write y la configuración de Packages del repositorio."),
    ("kubectl no conecta", "El secreto KUBE_CONFIG_B64 falta, está mal codificado o el endpoint del clúster no es accesible."),
    ("ImagePullBackOff", "Haga público el paquete de práctica o configure un imagePullSecret para ghcr.io."),
    ("deploy no queda Skipped", "Revise que needs: build-test esté al mismo nivel de indentación que runs-on."),
]
for title, text in problems:
    story.append(Paragraph(f"<b>{escape(title)}:</b> {escape(text)}", styles["BodyGuide"]))
story.append(Spacer(1, 5 * mm))
story.append(
    callout(
        "Capturas limpias",
        "Incluya nombre del workflow, SHA o mensaje del commit, nombres de jobs y estados. "
        "No muestre tokens, kubeconfig, secretos ni credenciales.",
        GREEN,
        LIGHT_GREEN,
    )
)
story.append(Spacer(1, 8 * mm))
story.append(Paragraph("Referencias oficiales", styles["Subsection"]))
story.append(
    Paragraph(
        '- Dependencias entre jobs: <link href="https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds" color="#1769E0">GitHub Actions - jobs.&lt;job_id&gt;.needs</link><br/>'
        '- Publicación de imágenes: <link href="https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images" color="#1769E0">GitHub Actions - Publishing Docker images</link>',
        styles["BodyGuide"],
    )
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(OUTPUT)
