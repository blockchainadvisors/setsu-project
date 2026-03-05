"""Generate RT_Project_Requirements.docx and RT_Costing_Schedule.docx"""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import json

# ── Shared styling helpers ──────────────────────────────────────────────

def set_font(run, name="Calibri", size=11, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_styled_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Calibri"
    return h

def add_para(doc, text, bold=False, size=11, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold)
    return p

def add_bullet(doc, text, level=0, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        set_font(r, bold=True)
        r2 = p.add_run(text)
        set_font(r2)
    else:
        for run in p.runs:
            run.clear()
        r = p.add_run(text)
        set_font(r)
    return p

def add_bullet_rich(doc, segments):
    """segments: list of (text, bold) tuples"""
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    for text, bold in segments:
        r = p.add_run(text)
        set_font(r, bold=bold)
    return p

def shade_cell(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def make_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        set_font(r, bold=True, size=10, color=(255, 255, 255))
        shade_cell(cell, "2E74B5")

    # Data rows
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            r = cell.paragraphs[0].add_run(str(val))
            set_font(r, size=10)
            if ri % 2 == 1:
                shade_cell(cell, "D6E4F0")

    if col_widths:
        for ri, row_obj in enumerate(table.rows):
            for ci, w in enumerate(col_widths):
                row_obj.cells[ci].width = Cm(w)

    return table

def add_code_block(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(1)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    return p


# ════════════════════════════════════════════════════════════════════════
# DOCUMENT 1: Project Requirements Document
# ════════════════════════════════════════════════════════════════════════

def generate_prd():
    doc = Document()

    # Default font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # ── Title page ──
    for _ in range(4):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Rhythmic Transmitters")
    set_font(r, size=28, bold=True, color=(46, 116, 181))
    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = t2.add_run("Project Requirements Document")
    set_font(r2, size=18, color=(46, 116, 181))

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for line in [
        "Client: Setsu Adachi / WhatsOn.Agency",
        "Date: 5 March 2026",
        "Document Version: 1.0",
        "Status: Pre-Contract Draft",
    ]:
        r = meta.add_run(line + "\n")
        set_font(r, size=11)

    doc.add_page_break()

    # ── 1. Introduction & Background ──
    add_styled_heading(doc, "1. Introduction & Background", level=1)
    add_para(doc, (
        "This document defines the technical requirements for the software component of "
        "Rhythmic Transmitters, an AHRC-funded research project exploring the intersection "
        "of Eurythmy movement practice and digital motion capture technology."
    ))
    add_para(doc, (
        "Rhythmic Transmitters is part of the CreaTech Frontiers Foundation programme, "
        "hosted at the University of Warwick's CreaTech Labs. The project investigates how "
        "digital tools can capture, analyse, and represent the flowing, intentional movements "
        "of Eurythmy \u2014 a movement art form developed from the work of Rudolf Steiner."
    ))
    add_para(doc, (
        "The purpose of this document is to define the technical scope for software development, "
        "establishing clear boundaries between what will be delivered under the current engagement "
        "and what falls into future phases."
    ))

    # ── 2. Project Phases Overview ──
    add_styled_heading(doc, "2. Project Phases Overview", level=1)
    add_para(doc, "The full project vision encompasses three phases:")
    add_bullet_rich(doc, [("Phase 1: Data Acquisition ", True), ("(IN SCOPE \u2014 primary deliverable)", False)])
    add_para(doc, (
        "Camera-based motion tracking software that captures body pose data from multiple "
        "simultaneous camera feeds during Eurythmy practice sessions."
    ), size=10, space_after=4)
    add_bullet_rich(doc, [("Phase 2: Data Analysis & Processing ", True), ("(STRETCH \u2014 partial if time allows)", False)])
    add_para(doc, (
        "Multi-camera calibration and 3D triangulation to produce true three-dimensional "
        "movement data from the 2D per-camera captures."
    ), size=10, space_after=4)
    add_bullet_rich(doc, [("Phase 3: Data Visualisation ", True), ("(OUT OF SCOPE \u2014 future work)", False)])
    add_para(doc, (
        "Artistic rendering of movement data as flowing line drawings and visual compositions "
        "derived from multi-camera 3D data."
    ), size=10, space_after=4)

    # ── 3. Camera Setup Specification ──
    add_styled_heading(doc, "3. Camera Setup Specification", level=1)
    add_para(doc, (
        "The system is designed for a 5-camera configuration providing 360-degree coverage "
        "of the performance space:"
    ))
    add_bullet_rich(doc, [("4 lateral cameras: ", True),
        ("Positioned at front, back, left, and right at 90-degree intervals around the "
         "performance area. Placed at approximately 1.5m height, 3\u20134m from the performance centre.", False)])
    add_bullet_rich(doc, [("1 overhead camera: ", True),
        ("Ceiling-mounted or on a tall tripod, pointing straight down over the performance area.", False)])
    add_para(doc, "All cameras are provided by CreaTech Labs at the University of Warwick.")
    add_para(doc, (
        "USB bandwidth consideration: With 5 cameras on one machine, MJPEG compressed streams "
        "are recommended. Each camera should use a separate USB port (ideally on different USB "
        "controllers) to avoid bandwidth contention."
    ))
    add_para(doc, (
        "Note: The overhead camera serves spatial path tracking (bird\u2019s-eye view of performer "
        "positions over time), not pose estimation. MediaPipe\u2019s pose detection does not perform "
        "reliably on top-down views. The four lateral cameras handle all pose detection."
    ))

    # ── 4. Phase 1 Requirements ──
    add_styled_heading(doc, "4. Phase 1 Requirements: Data Acquisition Software", level=1)

    add_styled_heading(doc, "4.1 Functional Requirements", level=2)
    frs = [
        ("FR1: Camera Discovery \u2014 ", "Enumerate all connected USB cameras via the browser\u2019s getUserMedia API."),
        ("FR2: Camera Assignment \u2014 ", "User assigns each detected camera to a named slot (Front, Back, Left, Right, Overhead)."),
        ("FR3: Multi-Camera Preview \u2014 ", "Display all 5 camera feeds simultaneously in a grid layout within the browser."),
        ("FR4: Per-Camera Pose Detection \u2014 ", "Run MediaPipe PoseLandmarker on each of the 4 lateral cameras in real time."),
        ("FR5: Skeleton Overlay \u2014 ", "Lightweight wireframe overlay on each preview feed showing detected body poses."),
        ("FR6: Session Recording \u2014 ", "Single button starts/stops simultaneous recording across all cameras."),
        ("FR7: Video Recording \u2014 ", "Each camera stream saved as WebM format via the MediaRecorder API."),
        ("FR8: Landmark Data Logging \u2014 ", "Per-camera JSONL file with timestamped pose landmarks (33 body points per person)."),
        ("FR9: Session Export \u2014 ", "Bundle all session files (video + landmarks + metadata) as a downloadable ZIP archive."),
        ("FR10: Video File Input \u2014 ", "Load pre-recorded video files for batch processing through the same pose detection pipeline."),
        ("FR11: Live Visualisation Mode \u2014 ", "Single-camera full-screen trail visualisation suitable for projection during practice sessions."),
        ("FR12: Multi-Person Detection \u2014 ", "Track up to 3 performers simultaneously per camera view."),
    ]
    for prefix, desc in frs:
        add_bullet_rich(doc, [(prefix, True), (desc, False)])

    add_styled_heading(doc, "4.2 Non-Functional Requirements", level=2)
    nfrs = [
        ("NFR1: Browser-Based \u2014 ", "Runs in Chrome or Edge with no installation or plugins required."),
        ("NFR2: Real-Time Performance \u2014 ", "Maintain 30fps processing on lateral cameras during live capture."),
        ("NFR3: Zero Licensing Cost \u2014 ", "All libraries and dependencies are free and open-source."),
        ("NFR4: No Backend Required \u2014 ", "Fully client-side application; no server infrastructure needed."),
        ("NFR5: Data Portability \u2014 ", "Exported JSONL and WebM files are usable by standard tools (Python, ffmpeg, etc.)."),
    ]
    for prefix, desc in nfrs:
        add_bullet_rich(doc, [(prefix, True), (desc, False)])

    # ── 5. Phase 2 Requirements (Stretch) ──
    add_styled_heading(doc, "5. Phase 2 Requirements: Data Analysis (Stretch)", level=1)
    add_para(doc, "If time allows within the 8-week timeline, the following may be partially delivered:")
    stretch = [
        "Camera calibration workflow (checkerboard pattern capture and intrinsic/extrinsic parameter computation)",
        "Multi-view landmark fusion (triangulate 2D per-camera landmarks into true 3D world positions)",
        "Basic movement metrics (velocity, range of motion, symmetry scores)",
    ]
    for s in stretch:
        add_bullet(doc, s)
    add_para(doc, (
        "Note: Phase 2 may leverage Caliscope, an open-source Python library (MIT licence) "
        "for multi-camera calibration and triangulation."
    ))

    # ── 6. Data Architecture ──
    add_styled_heading(doc, "6. Data Architecture", level=1)

    add_styled_heading(doc, "6.1 Landmark Data Schema", level=2)
    add_para(doc, "Each JSONL file contains one JSON object per frame per camera:")
    schema = json.dumps({
        "sessionId": "2026-03-15_rehearsal_01",
        "cameraId": "cam-front",
        "frameIndex": 1247,
        "timestamp": 41566.789,
        "performers": [
            {
                "personIndex": 0,
                "landmarks": [{"idx": 0, "x": 0.523, "y": 0.312, "z": -0.089, "visibility": 0.95}],
                "worldLandmarks": [{"idx": 0, "x": 0.12, "y": -0.34, "z": 0.78}]
            }
        ]
    }, indent=2)
    add_code_block(doc, schema)

    add_styled_heading(doc, "6.2 Session File Structure", level=2)
    structure = """{sessionId}/
  manifest.json                    -- session metadata (date, performers, notes)
  {sessionId}_cam-front.webm       -- video recording
  {sessionId}_cam-front.jsonl      -- landmark data
  {sessionId}_cam-back.webm
  {sessionId}_cam-back.jsonl
  {sessionId}_cam-left.webm
  {sessionId}_cam-left.jsonl
  {sessionId}_cam-right.webm
  {sessionId}_cam-right.jsonl
  {sessionId}_cam-overhead.webm    -- video only (no pose data)"""
    add_code_block(doc, structure)

    add_styled_heading(doc, "6.3 Storage Estimates", level=2)
    add_para(doc, (
        "Per hour per camera: approximately 15\u201320 MB for landmark data (JSONL) and "
        "500 MB\u20131 GB for video (WebM). A full 5-camera, 1-hour session will produce "
        "roughly 2.5\u20135 GB of total data."
    ))

    # ── 7. Technology Stack ──
    add_styled_heading(doc, "7. Technology Stack", level=1)
    make_table(doc,
        ["Layer", "Technology", "Cost"],
        [
            ["Pose Estimation", "MediaPipe PoseLandmarker (via CDN)", "Free"],
            ["Multi-Camera", "Browser getUserMedia API", "Free"],
            ["Video Recording", "MediaRecorder API (WebM)", "Free"],
            ["Visualisation", "HTML5 Canvas / WebGL", "Free"],
            ["Data Export", "JSZip (via CDN)", "Free"],
            ["Application", "Vanilla JS (ES Modules), no build step", "Free"],
            ["Phase 2 (if applicable)", "Caliscope (Python, MIT licence)", "Free"],
        ],
        col_widths=[5, 8, 2.5]
    )

    # ── 8. Camera Synchronisation ──
    add_styled_heading(doc, "8. Camera Synchronisation", level=1)
    add_para(doc, "Phase 1 uses software timestamp alignment:")
    sync_points = [
        "Each frame is timestamped via performance.now() at the moment of MediaPipe processing",
        "Accuracy: within ~16\u201333ms (one frame period at 30\u201360fps)",
        "Sufficient for Eurythmy\u2019s flowing movement tempo (gestures typically transition over 0.5\u20132 seconds)",
        "Hardware synchronisation (genlock, external trigger) is deferred to potential future phases",
    ]
    for s in sync_points:
        add_bullet(doc, s)

    # ── 9. Technical Risks & Mitigations ──
    add_styled_heading(doc, "9. Technical Risks & Mitigations", level=1)
    make_table(doc,
        ["Risk", "Probability", "Impact", "Mitigation"],
        [
            [
                "5 simultaneous MediaPipe instances exceed GPU budget",
                "High", "Medium",
                "Process 2\u20133 cameras live, batch-process rest from recorded video"
            ],
            [
                "USB bandwidth with 5 cameras on one machine",
                "Medium", "Medium",
                "Use separate USB ports/controllers; reduce overhead camera resolution"
            ],
            [
                "Long recording sessions (30\u201360 min) cause browser memory issues",
                "Medium", "High",
                "Chunked recording via File System Access API; periodic flush to disk"
            ],
            [
                "Limited practitioner testing availability",
                "High", "Medium",
                "Schedule first test by Week 4; support video file input for async processing"
            ],
        ],
        col_widths=[5, 2.5, 2, 6]
    )

    # ── 10. Assumptions & Dependencies ──
    add_styled_heading(doc, "10. Assumptions & Dependencies", level=1)
    assumptions = [
        "CreaTech Labs provides all camera hardware, tripods, and mounting equipment",
        "A computer with 4+ USB ports and a dedicated GPU is available at the lab",
        "Chrome or Edge browser is available on the lab computer",
        "Practitioner testing sessions can be scheduled within the project timeline",
        "IP ownership per collaborator brief: all new IP owned by WhatsOn.Agency",
    ]
    for a in assumptions:
        add_bullet(doc, a)

    # ── 11. Out of Scope ──
    add_styled_heading(doc, "11. Out of Scope", level=1)
    oos = [
        "Professional motion capture integration (Vicon, OptiTrack)",
        "Mobile app development",
        "Cloud storage or server infrastructure",
        "Phase 3 data visualisation (flowing line drawings from multi-camera 3D data)",
        "Audio capture or processing",
    ]
    for o in oos:
        add_bullet(doc, o)

    doc.save("/home/neylaur/setsu-project/RT_Project_Requirements.docx")
    print("Created RT_Project_Requirements.docx")


# ════════════════════════════════════════════════════════════════════════
# DOCUMENT 2: Costing Plan & Schedule
# ════════════════════════════════════════════════════════════════════════

def generate_costing():
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # ── Title page ──
    for _ in range(4):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Rhythmic Transmitters")
    set_font(r, size=28, bold=True, color=(46, 116, 181))
    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = t2.add_run("Costing Plan & Schedule")
    set_font(r2, size=18, color=(46, 116, 181))

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for line in [
        "Client: Setsu Adachi / WhatsOn.Agency",
        "Date: 5 March 2026",
        "Document Version: 1.0",
        "Status: Pre-Contract Draft",
    ]:
        r = meta.add_run(line + "\n")
        set_font(r, size=11)

    doc.add_page_break()

    # ── 1. Project Summary ──
    add_styled_heading(doc, "1. Project Summary", level=1)
    summary_items = [
        ("Fixed Price: ", "\u00a35,000 (inclusive of all software development and technical specification)"),
        ("Duration: ", "8 weeks"),
        ("Hardware: ", "Provided by CreaTech Labs (not included in this budget)"),
        ("Software Licensing: ", "\u00a30 (all open-source tools)"),
    ]
    for prefix, desc in summary_items:
        add_bullet_rich(doc, [(prefix, True), (desc, False)])

    # ── 2. Milestone Schedule ──
    add_styled_heading(doc, "2. Milestone Schedule with Fixed Pricing", level=1)
    make_table(doc,
        ["Milestone", "Deliverable", "Week", "Payment"],
        [
            ["M0: Contract Signing", "Signed agreement, project kickoff", "Week 0", "\u00a3500 (deposit)"],
            ["M1: Foundation", "Multi-camera preview dashboard, camera assignment UI, single-camera pose detection working", "Week 2", "\u00a31,000"],
            ["M2: Core Pipeline", "Multi-camera pose detection, session recording (video + landmarks), session export (ZIP)", "Week 4", "\u00a31,500"],
            ["M3: Complete Phase 1", "Video file batch processing, live visualisation mode, skeleton overlays, practitioner testing", "Week 6", "\u00a31,250"],
            ["M4: Handoff", "Bug fixes, documentation (setup guide + user guide), Phase 2 groundwork if time allows", "Week 8", "\u00a3750"],
            ["Total", "", "", "\u00a35,000"],
        ],
        col_widths=[4, 7, 2, 3]
    )

    # ── 3. Payment Terms ──
    add_styled_heading(doc, "3. Payment Terms", level=1)
    terms = [
        "M0 deposit (\u00a3500) is due on contract signing before work begins.",
        "Milestone payments are due within 14 days of milestone delivery and acceptance.",
        "Milestone acceptance: client reviews the deliverable and confirms it meets the described scope.",
        "If a milestone is delayed due to external dependencies (lab access, practitioner availability), the payment timeline adjusts accordingly.",
    ]
    for t in terms:
        add_bullet(doc, t)

    # ── 4. Weekly Breakdown ──
    add_styled_heading(doc, "4. Weekly Breakdown", level=1)
    make_table(doc,
        ["Week", "Activities", "Deliverables"],
        [
            ["1", "Camera discovery/selection UI, multi-camera preview grid, test with lab hardware", "Working multi-camera preview"],
            ["2", "MediaPipe integration on multiple cameras, performance testing with 4\u20135 simultaneous feeds", "M1 delivery: dashboard + pose detection"],
            ["3", "Session recording (video + landmarks), JSONL data logging, MediaRecorder integration", "Recording pipeline working"],
            ["4", "Session export (ZIP bundling), session metadata form, practitioner test session #1", "M2 delivery: core capture pipeline"],
            ["5", "Video file batch processing, live trail visualisation mode (full-screen projection)", "Batch + live modes working"],
            ["6", "Skeleton overlay on all camera views, refinements from practitioner feedback, test session #2", "M3 delivery: complete Phase 1"],
            ["7", "Bug fixes, setup documentation, user guide, overhead spatial tracking (stretch)", "Documentation complete"],
            ["8", "Final testing, Phase 2 groundwork (camera calibration prep), project handoff", "M4 delivery: final handoff"],
        ],
        col_widths=[1.5, 8, 5]
    )

    # ── 5. What's Included ──
    add_styled_heading(doc, "5. What\u2019s Included", level=1)
    included = [
        "All software development for Phase 1 (data acquisition system)",
        "Technical specification document",
        "Setup guide (how to configure cameras and run the software)",
        "User guide (how to capture sessions and export data)",
        "Up to 2 on-site practitioner testing sessions (at CreaTech Labs or practice venue)",
        "Bug fixes during the 8-week development period",
        "Source code delivered via Git repository",
    ]
    for i in included:
        add_bullet(doc, i)

    # ── 6. What's Not Included ──
    add_styled_heading(doc, "6. What\u2019s Not Included", level=1)
    excluded = [
        "Camera hardware or physical equipment (provided by CreaTech Labs)",
        "Phase 2 development beyond initial groundwork (available as a separate engagement)",
        "Phase 3 development (available as a separate engagement)",
        "Ongoing maintenance or support after Week 8",
        "Travel costs beyond 2 on-site sessions",
        "Server hosting or cloud infrastructure",
    ]
    for e in excluded:
        add_bullet(doc, e)

    # ── 7. Change Management ──
    add_styled_heading(doc, "7. Change Management", level=1)
    changes = [
        "Scope changes requested after contract signing will be assessed for impact.",
        "Minor adjustments within existing milestones: no additional cost.",
        "Significant scope additions: quoted separately with written agreement before work begins.",
    ]
    for c in changes:
        add_bullet(doc, c)

    doc.save("/home/neylaur/setsu-project/RT_Costing_Schedule.docx")
    print("Created RT_Costing_Schedule.docx")


if __name__ == "__main__":
    generate_prd()
    generate_costing()
    print("Done!")
