import os
import sys
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# ----------------------------------------------------------------------
# 1. Numbered Canvas for Dynamic "Page X of Y" and Running Headers
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Omit header on first page (Cover banner)
        if self._pageNumber > 1:
            # Running Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#4338CA"))
            self.drawString(40, 755, "AdPulse")
            
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawString(80, 755, "|   Full-Stack Marketing AI & Quant Platform — Technical Interview Guide")
            self.drawRightString(572, 755, "System Architecture & Engineering")
            
            # Header separator line
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.75)
            self.line(40, 747, 572, 747)

        # Running Footer (on all pages)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(40, 38, 572, 38)
        
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#4338CA"))
        self.drawString(40, 26, "AdPulse")
        
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(80, 26, "|   Full-Stack AI Engineering, Statistical Econometrics & MLOps Scaling Guide")
        
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(572, 26, page_str)
        
        self.restoreState()


# ----------------------------------------------------------------------
# 2. Main PDF Generation Function
# ----------------------------------------------------------------------
def generate_interview_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=50,
        bottomMargin=48,
    )
    
    # Base palette
    PRIMARY = colors.HexColor("#0F172A")       # Slate 900
    SECONDARY = colors.HexColor("#312E81")     # Indigo 900
    ACCENT = colors.HexColor("#4338CA")        # Indigo 700
    ACCENT_VIBRANT = colors.HexColor("#4F46E5")# Indigo 600
    ACCENT_LIGHT = colors.HexColor("#EEF2FF")  # Indigo 50
    EMERALD = colors.HexColor("#047857")       # Emerald 700
    EMERALD_LIGHT = colors.HexColor("#ECFDF5") # Emerald 50
    AMBER = colors.HexColor("#B45309")         # Amber 700
    AMBER_LIGHT = colors.HexColor("#FFFBEB")   # Amber 50
    TEXT_DARK = colors.HexColor("#1E293B")     # Slate 800
    TEXT_MUTED = colors.HexColor("#64748B")    # Slate 500
    BORDER = colors.HexColor("#E2E8F0")        # Slate 200
    CARD_BG = colors.HexColor("#F8FAFC")       # Slate 50
    CODE_BG = colors.HexColor("#0F172A")       # Slate 900
    
    # Typography / Styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=27,
        textColor=PRIMARY,
    )
    
    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15,
        textColor=TEXT_MUTED,
    )
    
    meta_tag_style = ParagraphStyle(
        "CoverMeta",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=11,
        textColor=ACCENT,
    )
    
    meta_val_style = ParagraphStyle(
        "CoverMetaVal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.8,
        leading=11,
        textColor=TEXT_DARK,
    )
    
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=PRIMARY,
        spaceBefore=12,
        spaceAfter=5,
        keepWithNext=True,
    )
    
    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14.5,
        textColor=ACCENT,
        spaceBefore=9,
        spaceAfter=3,
        keepWithNext=True,
    )
    
    h3_style = ParagraphStyle(
        "Heading3_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12.5,
        textColor=TEXT_DARK,
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    )
    
    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.3,
        leading=12,
        textColor=TEXT_DARK,
        spaceAfter=3,
    )
    
    bullet_style = ParagraphStyle(
        "Bullet_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.3,
        leading=11.8,
        textColor=TEXT_DARK,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5,
    )
    
    code_block = ParagraphStyle(
        "CodeBlock",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.2,
        leading=10,
        textColor=colors.HexColor("#E2E8F0"),
    )
    
    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.6,
        leading=10.5,
        textColor=TEXT_DARK,
    )
    
    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.6,
        leading=10.5,
        textColor=PRIMARY,
    )
    
    table_header = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=11,
        textColor=colors.white,
    )
    
    callout_text = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11.5,
        textColor=TEXT_DARK,
    )
    
    callout_bold = ParagraphStyle(
        "CalloutBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=11.5,
        textColor=PRIMARY,
    )
    
    story = []
    
    # ------------------------------------------------------------------
    # Helper Components
    # ------------------------------------------------------------------
    def callout_box(title: str, text: str, border_color=ACCENT_VIBRANT, bg_color=ACCENT_LIGHT):
        content = [
            Paragraph(f"<b>{title}</b>", callout_bold),
            Spacer(1, 2),
            Paragraph(text, callout_text),
        ]
        t = Table([[content]], colWidths=[532])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), bg_color),
            ('BOX', (0,0), (-1,-1), 0.5, BORDER),
            ('LINELEFT', (0,0), (-1,-1), 3.5, border_color),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 9),
            ('RIGHTPADDING', (0,0), (-1,-1), 9),
        ]))
        return t

    def code_box(code_str: str):
        lines = code_str.strip().split("\n")
        para_list = [Paragraph(line.replace(" ", "&nbsp;"), code_block) for line in lines]
        t = Table([[para_list]], colWidths=[532])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), CODE_BG),
            ('CORNERPAD', (0,0), (-1,-1), 4),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 9),
            ('RIGHTPADDING', (0,0), (-1,-1), 9),
        ]))
        return t

    def section_divider():
        return HRFlowable(width="100%", thickness=1, color=BORDER, spaceBefore=6, spaceAfter=6)

    # ------------------------------------------------------------------
    # COVER / TITLE BANNER
    # ------------------------------------------------------------------
    banner_data = [
        [
            Paragraph("AdPulse: Total Project Master Overview", title_style),
        ],
        [
            Paragraph(
                "End-to-End System Architecture, Granular Codebase Walkthrough, Statistical Foundations, "
                "Enterprise Scaling Blueprint & Comprehensive Technical Interview Guide",
                subtitle_style
            )
        ],
    ]
    banner_table = Table(banner_data, colWidths=[532])
    banner_table.setStyle(TableStyle([
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(banner_table)
    story.append(Spacer(1, 6))

    # Metadata Grid
    meta_data = [
        [
            Paragraph("<b>PROJECT DOMAIN:</b>", meta_tag_style),
            Paragraph("Ad-Tech / Multi-Channel Revenue Forecasting & Risk Optimization", meta_val_style),
            Paragraph("<b>CORE BACKEND:</b>", meta_tag_style),
            Paragraph("FastAPI (Python), Uvicorn, BackgroundTasks, Pydantic v2", meta_val_style),
        ],
        [
            Paragraph("<b>ML / STATS ENGINE:</b>", meta_tag_style),
            Paragraph("Meta Prophet, Statsmodels (QuantReg), Scikit-Learn, PyArrow", meta_val_style),
            Paragraph("<b>STORAGE LAYER:</b>", meta_tag_style),
            Paragraph("SQLite (Metadata Registry), Joblib (Binaries), Parquet (History)", meta_val_style),
        ],
        [
            Paragraph("<b>FRONTEND CLIENT:</b>", meta_tag_style),
            Paragraph("React 19, Vite, Tailwind CSS, Recharts, Lucide, Axios", meta_val_style),
            Paragraph("<b>GENAI LAYER:</b>", meta_tag_style),
            Paragraph("Google Gemini 2.5 Flash via google-genai SDK (Data Scientist Persona)", meta_val_style),
        ]
    ]
    meta_table = Table(meta_data, colWidths=[95, 175, 95, 167])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 1: EXECUTIVE SUMMARY & THE INTERVIEW PITCH
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive Summary & The Interview Pitch", h1_style))
    story.append(section_divider())
    
    story.append(Paragraph(
        "When an interviewer asks <i>'Tell me about your project'</i> or <i>'What did you build?'</i>, "
        "your response needs to communicate three things instantly: <b>the high-impact business problem</b>, "
        "<b>your sophisticated technical solution</b>, and <b>why it's better than standard industry approaches</b>.",
        body_style
    ))
    
    pitch_data = [
        [
            Paragraph("<b>The 30-Second Elevator Pitch (For HR / Recruiter / Hiring Manager)</b>", callout_bold),
        ],
        [
            Paragraph(
                "<i>\"I built AdPulse, a full-stack predictive marketing intelligence platform that helps growth marketers "
                "forecast multi-channel revenue and optimize budget allocations across Google, Meta, and Bing Ads. "
                "Rather than relying on flat averages or black-box predictions, AdPulse uses a hybrid ML architecture "
                "(Meta Prophet and Statsmodels Quantile Regression) to output deterministic median projections and a 10% downside "
                "risk floor. It features an asynchronous FastAPI backend, interactive React 19 simulation sliders, "
                "and integrates Google Gemini 2.5 Flash to automatically translate raw econometric coefficients into executive strategic insights.\"</i>",
                callout_text
            )
        ]
    ]
    t_pitch = Table(pitch_data, colWidths=[532])
    t_pitch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), ACCENT_LIGHT),
        ('LINELEFT', (0,0), (-1,-1), 3.5, ACCENT_VIBRANT),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 9),
        ('RIGHTPADDING', (0,0), (-1,-1), 9),
    ]))
    story.append(t_pitch)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>The 2-Minute Technical Pitch (For Senior Engineers / Tech Leads)</b>", h2_style))
    story.append(Paragraph(
        "<i>\"In digital advertising, marketers struggle with three core issues: multi-channel attribution silos, diminishing returns on ad spend, "
        "and asymmetric financial downside risk. Most commercial tools either give single-point OLS estimates (which ignore fat-tail drawdowns) "
        "or naively ask an LLM to predict revenue from raw CSVs (which causes severe hallucinations).<br/><br/>"
        "To solve this, I designed a 3-tier decoupled architecture:<br/>"
        "<b>1. Defensive Ingestion & Normalization:</b> Raw CSV/Excel dumps from Google, Meta, and Bing with completely different column schemas "
        "(e.g., Google micro-dollars vs Meta conversions vs Bing dates) are parsed in-memory via BytesIO and normalized into a unified schema.<br/>"
        "<b>2. Adaptive Dual-Engine ML Pipeline:</b> Depending on data volume, the backend dynamically routes to either Meta Prophet (with US holiday priors "
        "and spend regressors for large datasets >10k rows) or Quantile Regression on weekly resampled aggregates with Fourier seasonal harmonics. "
        "Crucially, we train a 50th percentile (median) model and a 10th percentile (risk floor) model, deriving an implied Gaussian distribution that feeds "
        "an interactive Recharts probability curve.<br/>"
        "<b>3. Non-Blocking Async Orchestration & GenAI Decision Support:</b> Heavy ML training runs in FastAPI BackgroundTasks tracked via a polling "
        "state machine. When marketers adjust budget sliders on the frontend, the model instantly computes revised ROAS and feeds the hard econometric weights "
        "to Gemini 2.5 Flash, which synthesizes actionable budget reallocations without ever hallucinating raw numbers.\"</i>",
        body_style
    ))
    story.append(Spacer(1, 6))

    # ------------------------------------------------------------------
    # SECTION 2: HIGH-LEVEL ARCHITECTURE & COMPONENT MATRIX
    # ------------------------------------------------------------------
    story.append(Paragraph("2. High-Level Architecture & End-to-End Data Flow", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "The AdPulse architecture enforces strict separation of concerns across 5 distinct tiers: "
        "<b>Presentation (React 19)</b>, <b>API Gateway & Coordination (FastAPI)</b>, <b>Computational Engine (Prophet/QuantReg)</b>, "
        "<b>Persistence (SQLite + Joblib + Parquet)</b>, and <b>Cognitive Synthesis (Gemini 2.5 Flash)</b>.",
        body_style
    ))
    story.append(Spacer(1, 3))

    arch_matrix_data = [
        [
            Paragraph("Tier / Layer", table_header),
            Paragraph("Technologies Used", table_header),
            Paragraph("Core Responsibility", table_header),
            Paragraph("Key Architectural Design Choice", table_header),
        ],
        [
            Paragraph("<b>Presentation Client</b>", table_cell_bold),
            Paragraph("React 19, Vite, Tailwind CSS, Recharts, Lucide, Axios", table_cell),
            Paragraph("Multi-file staging, asynchronous training polling, 500ms debounced What-If simulation, Markdown rendering.", table_cell),
            Paragraph("Client-side statistical aggregation (root-sum-square std dev) avoids round-trip latency on slider adjustments.", table_cell),
        ],
        [
            Paragraph("<b>API Gateway & Async Core</b>", table_cell_bold),
            Paragraph("FastAPI, Uvicorn, BackgroundTasks, Pydantic v2", table_cell),
            Paragraph("REST endpoints, multipart file parsing, background task thread pool, in-memory model cache, job state machine.", table_cell),
            Paragraph("Immediate 200 OK + UUID job_id return prevents HTTP 504 gateway timeouts during intensive model training.", table_cell),
        ],
        [
            Paragraph("<b>Data Ingestion & ETL</b>", table_cell_bold),
            Paragraph("Pandas, NumPy, BytesIO", table_cell),
            Paragraph("In-memory parsing of .csv/.xlsx/.xls, channel-specific column mapping, defensive type coercion, zero-imputation.", table_cell),
            Paragraph("In-memory streaming via BytesIO eliminates disk I/O bottlenecks and temporary file leakage.", table_cell),
        ],
        [
            Paragraph("<b>Machine Learning Engine</b>", table_cell_bold),
            Paragraph("Prophet, Statsmodels (QuantReg), Scikit-Learn", table_cell),
            Paragraph("Dynamic model routing, weekly resampling, Fourier harmonic seasonality, dual quantile fitting (q=0.5, q=0.1), R² validation.", table_cell),
            Paragraph("Quantile loss (pinball) models true asymmetric marketing risk floor; spend beta weights provide marginal ROAS.", table_cell),
        ],
        [
            Paragraph("<b>Hybrid Persistence</b>", table_cell_bold),
            Paragraph("SQLite (adpulse.db), Joblib, PyArrow (Parquet)", table_cell),
            Paragraph("Model metadata registry, binary serialization of fitted models, high-compression columnar historical storage.", table_cell),
            Paragraph("Decouples relational queries (fast metadata listing) from heavy binary model loading and columnar analytics.", table_cell),
        ],
        [
            Paragraph("<b>Generative AI Layer</b>", table_cell_bold),
            Paragraph("Google Gemini 2.5 Flash, google-genai SDK", table_cell),
            Paragraph("Translates mathematical forecast payload into structured, actionable C-level marketing insights.", table_cell),
            Paragraph("Compute-first paradigm: LLM is strictly an interpreter of hard math, completely eliminating numerical hallucination.", table_cell),
        ],
    ]
    t_arch = Table(arch_matrix_data, colWidths=[90, 110, 160, 172], repeatRows=1)
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 3: CODEBASE DEEP-DIVE (FILE BY FILE)
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Detailed Codebase Walkthrough (File-by-File & Method-by-Method)", h1_style))
    story.append(section_divider())
    
    story.append(Paragraph(
        "An exceptional candidate can quote exact method names, parameters, data transformations, and design decisions from memory. "
        "Here is the granular breakdown of every module in the repository.",
        body_style
    ))
    story.append(Spacer(1, 3))

    # 3.1 backend/main.py
    story.append(Paragraph("3.1 backend/main.py — The FastAPI Application Core", h2_style))
    story.append(Paragraph(
        "<b>Role:</b> Serves as the nervous system of the backend. Configures CORS, lifecycle startup hooks, global in-memory state, "
        "and handles all RESTful routing.",
        body_style
    ))
    story.append(Paragraph("<b>Key Variables & State Management:</b>", h3_style))
    story.append(Paragraph(
        "• <font name='Courier-Bold'>trained_models: Dict[str, Any]</font> — In-memory dictionary holding active model dictionaries keyed by channel ('google', 'meta', 'bing').<br/>"
        "• <font name='Courier-Bold'>historical_data: Dict[str, pd.DataFrame]</font> — In-memory cache of weekly resampled historical metrics.<br/>"
        "• <font name='Courier-Bold'>training_jobs: Dict[str, Dict[str, Any]]</font> — Volatile dictionary tracking job states: status, progress %, metrics, model type.",
        bullet_style
    ))
    story.append(Paragraph("<b>Critical Methods & Endpoints:</b>", h3_style))
    story.append(Paragraph(
        "• <font name='Courier-Bold'>@app.on_event(\"startup\")</font>: Calls <font name='Courier'>init_db()</font>, then runs <font name='Courier'>load_latest_models()</font> "
        "and <font name='Courier'>load_historical_data()</font>. This ensures that server restarts don't wipe active models; state is seamlessly restored from SQLite/Joblib.<br/>"
        "• <font name='Courier-Bold'>POST /api/upload-and-train</font>: Receives optional multipart files (<font name='Courier'>bing_file, google_file, meta_file</font>). "
        "Reads file bytes asynchronously, invokes <font name='Courier'>ingest_channels()</font>, allocates a UUID4 <font name='Courier'>job_id</font>, initializes the job dictionary "
        "with status='Pending', and registers <font name='Courier'>background_training_task</font> on FastAPI's <font name='Courier'>BackgroundTasks</font> queue. "
        "Returns immediately with HTTP 200.<br/>"
        "• <font name='Courier-Bold'>background_training_task(job_id, master_df, channel_file_info)</font>: Asynchronous worker function. Implements a progress callback "
        "that updates the in-memory progress integer (0-100%). Calls <font name='Courier'>train_all_channels()</font>, commits serialized artifacts to disk via "
        "<font name='Courier'>save_model()</font> and <font name='Courier'>save_historical_data()</font>, records metadata in SQLite, and transitions job status to 'Success'.<br/>"
        "• <font name='Courier-Bold'>GET /api/status/{job_id}</font>: Returns current job status, progress %, model type, R² accuracy, and channel breakdown.<br/>"
        "• <font name='Courier-Bold'>POST /api/forecast</font>: Accepts <font name='Courier'>ForecastRequest</font> (horizon_days, budget_modifiers, optional job_id). "
        "If a specific <font name='Courier'>job_id</font> is passed, it calls <font name='Courier'>load_workspace(job_id)</font> to pull historical run artifacts; otherwise, uses active memory. "
        "Converts days to weeks (<font name='Courier'>max(1, horizon_days // 7)</font>) and invokes <font name='Courier'>forecast_channel()</font> for each active channel.<br/>"
        "• <font name='Courier-Bold'>POST /api/interpret</font>: Accepts <font name='Courier'>InterpretRequest</font> (forecast metrics JSON). Verifies <font name='Courier'>GEMINI_API_KEY</font>, "
        "initializes <font name='Courier'>genai.Client</font>, formats a structured prompt, calls <font name='Courier'>gemini-2.5-flash</font>, and returns clean markdown.<br/>"
        "• <font name='Courier-Bold'>GET /api/workspaces</font>: Queries SQLite and groups models by <font name='Courier'>job_id</font>, sorted descending by timestamp, powering the frontend sidebar.",
        bullet_style
    ))
    story.append(Spacer(1, 5))

    # 3.2 backend/feature_engineering.py & data_ingestion.py
    story.append(Paragraph("3.2 backend/data_ingestion.py & feature_engineering.py — Defensive ETL", h2_style))
    story.append(Paragraph(
        "<b>The Business Reality:</b> In multi-channel marketing, every platform exports data in completely incompatible dialects. "
        "Google uses micro-currency integers and date segments; Meta uses lowercase naming and start dates; Bing uses Gregorian date strings. "
        "A single unhandled null or misspelled column crashes downstream ML pipelines.",
        body_style
    ))
    story.append(Paragraph("<b>The Engineering Solution:</b>", h3_style))
    story.append(Paragraph(
        "• <font name='Courier-Bold'>read_upload(content: bytes, filename: str)</font>: Wraps raw file bytes in Python's <font name='Courier'>BytesIO</font>. "
        "Dispatches to <font name='Courier'>pd.read_csv()</font> or <font name='Courier'>pd.read_excel()</font> based on extension. Prevents saving temporary files to disk.<br/>"
        "• <font name='Courier-Bold'>extract_google_features(df)</font>: Checks for <font name='Courier'>metrics_cost_micros</font>; if found, divides by 1,000,000 to convert to US Dollars (<font name='Courier'>Spend</font>). "
        "Maps <font name='Courier'>metrics_conversions_value</font> to <font name='Courier'>Revenue</font> and <font name='Courier'>segments_date</font> to <font name='Courier'>TimePeriod</font>.<br/>"
        "• <font name='Courier-Bold'>extract_meta_features(df)</font>: Renames <font name='Courier'>spend</font> to <font name='Courier'>Spend</font>, <font name='Courier'>conversion</font> to <font name='Courier'>Revenue</font>, "
        "and <font name='Courier'>date_start</font> to <font name='Courier'>TimePeriod</font>.<br/>"
        "• <font name='Courier-Bold'>extract_bing_features(df)</font>: Maps <font name='Courier'>Gregorian date</font> to <font name='Courier'>TimePeriod</font>, defaults missing Spend/Revenue to 0.<br/>"
        "• <font name='Courier-Bold'>ingest_channels(files)</font>: Dispatches to channel extractors, concatenates frames into a master DataFrame, and applies defensive type coercion: "
        "<font name='Courier'>pd.to_numeric(errors=\"coerce\").fillna(0)</font> for Spend and Revenue, and <font name='Courier'>pd.to_datetime(errors=\"coerce\")</font> for TimePeriod.",
        bullet_style
    ))
    story.append(Spacer(1, 5))

    # 3.3 backend/model_manager.py
    story.append(Paragraph("3.3 backend/model_manager.py — Adaptive Machine Learning & Econometric Modeling", h2_style))
    story.append(Paragraph(
        "This file contains the statistical and mathematical heart of AdPulse. It implements dynamic algorithm selection, "
        "weekly temporal aggregation, harmonic feature engineering, dual quantile optimization, and probabilistic Gaussian curve synthesis.",
        body_style
    ))
    
    ml_comp_data = [
        [
            Paragraph("Model Strategy", table_header),
            Paragraph("Trigger Condition", table_header),
            Paragraph("Internal Mechanics & Hyperparameters", table_header),
            Paragraph("Output & Econometric Value", table_header),
        ],
        [
            Paragraph("<b>Meta Prophet</b><br/>(Decomposable Time-Series)", table_cell_bold),
            Paragraph("Total dataset rows > 10,000", table_cell),
            Paragraph("• <font name='Courier'>growth='linear'</font><br/>• <font name='Courier'>seasonality_mode='multiplicative'</font><br/>• <font name='Courier'>changepoint_prior_scale=0.05</font><br/>• <font name='Courier'>yearly_seasonality=True</font><br/>• US Country Holidays prior added<br/>• Spend added as exogenous regressor", table_cell),
            Paragraph("• Point forecast (<font name='Courier'>yhat</font>)<br/>• Lower bound (<font name='Courier'>yhat_lower</font>)<br/>• Marginal Spend Beta (<font name='Courier'>regressor_coefficients</font>) representing channel efficiency (ROAS).", table_cell),
        ],
        [
            Paragraph("<b>Statsmodels QuantReg</b><br/>(Quantile Regression)", table_cell_bold),
            Paragraph("Total dataset rows <= 10,000 (Small to Mid Data)", table_cell),
            Paragraph("• Weekly resampling (<font name='Courier'>W-MON</font>) to eliminate day-of-week volatility.<br/>• Linear trend index: <font name='Courier'>trend_idx = np.arange(N)</font><br/>• Fourier Harmonics: <font name='Courier'>sin(2*pi*day/365.25)</font> and <font name='Courier'>cos(2*pi*day/365.25)</font><br/>• Dual optimization: Median (<font name='Courier'>q=0.5</font>) and Downside Risk Floor (<font name='Courier'>q=0.1</font>).", table_cell),
            Paragraph("• Median expected revenue (<font name='Courier'>mod_50</font>)<br/>• 10% Conservative Risk Floor (<font name='Courier'>mod_10</font>)<br/>• Spend coefficient (<font name='Courier'>params['spend']</font>) = marginal dollar return.", table_cell),
        ]
    ]
    t_ml = Table(ml_comp_data, colWidths=[90, 80, 180, 182], repeatRows=1)
    t_ml.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
    ]))
    story.append(t_ml)
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>The Mathematical Probabilistic Derivation:</b>", h3_style))
    story.append(Paragraph(
        "A critical interview question is: <i>'How did you calculate the probability distribution curve on the frontend?'</i><br/>"
        "Your code uses the mathematical relationship between the 50th percentile (median) and the 10th percentile (lower bound) under a Gaussian assumption:<br/>"
        "1. In a normal distribution, the 10th percentile corresponds to z = -1.282 standard deviations from the mean (P(Z &le; -1.282) &asymp; 0.10).<br/>"
        "2. Therefore, the distance between median revenue and 10% lower bound is: &Delta; = &mu; - Floor<sub>10%</sub> = 1.282 &middot; &sigma;.<br/>"
        "3. Implied standard deviation is derived directly: <b>&sigma;<sub>implied</sub> = max(1.0, (&mu; - Floor<sub>10%</sub>) / 1.282)</b>.<br/>"
        "4. Your code generates a 50-point linear space across [&mu; - 3&sigma;, &mu; + 3&sigma;], evaluates the Gaussian Probability Density Function (PDF): "
        "f(x) = (1 / (&sigma;&radic;(2&pi;))) &middot; exp(-0.5 &middot; ((x - &mu;) / &sigma;)<sup>2</sup>), "
        "normalizes the sum to 100%, and outputs a clean JSON array of <font name='Courier'>{'revenue': float, 'probability': float}</font> points for Recharts.",
        body_style
    ))
    story.append(Spacer(1, 5))

    # 3.4 backend/persistence.py
    story.append(Paragraph("3.4 backend/persistence.py — The Hybrid Storage Strategy", h2_style))
    story.append(Paragraph(
        "AdPulse does not dump everything into a SQL database, nor does it store unmanaged files on disk. "
        "It uses a <b>hybrid persistence pattern</b> tailored to machine learning systems:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>SQLite (<font name='Courier'>backend/db/adpulse.db</font>):</b> Stores structured metadata across two tables: "
        "<font name='Courier'>datasets</font> (tracks upload history, channel, row counts, timestamps) and "
        "<font name='Courier'>trained_models</font> (tracks model ID, job ID, channel, model type, R² metrics JSON, file path, and training timestamp).<br/>"
        "• <b>Joblib (<font name='Courier'>backend/saved_models/{channel}_{job_id}.joblib</font>):</b> Serializes complex Python objects "
        "(fitted Prophet instances, Statsmodels RegressionResults wrappers, beta weights, and baseline trend indices) with optimized compression.<br/>"
        "• <b>Apache Parquet (<font name='Courier'>backend/db/historical_{channel}_{job_id}.parquet</font>):</b> "
        "Stores cleaned historical weekly time-series data using PyArrow. Parquet provides 10x-50x compression over CSV, preserves strict column datatypes, "
        "and loads into Pandas in milliseconds during What-If simulation requests.",
        bullet_style
    ))
    story.append(Spacer(1, 5))

    # 3.5 frontend components
    story.append(Paragraph("3.5 frontend/ — React 19 UI & Client-Side Statistical Aggregation", h2_style))
    story.append(Paragraph(
        "• <b><font name='Courier'>App.jsx</font>:</b> Main application shell. Fetches workspace runs on mount via <font name='Courier'>GET /api/workspaces</font>. "
        "Maintains <font name='Courier'>activeJobId</font> state and provides a left sidebar that allows users to seamlessly switch between historical training runs. "
        "When training completes on the pipeline tab, it automatically refreshes the workspace list, sets the active job to the new run, and switches to the forecasting tab.<br/>"
        "• <b><font name='Courier'>TrainingPipeline.jsx</font>:</b> Implements platform-specific staging cards for Bing (Blue), Google (Amber), and Meta (Violet). "
        "Manages the multi-stage training lifecycle: <font name='Courier'>Pending -> Training -> Success / Failed</font>. "
        "Uses an asynchronous polling interval hitting <font name='Courier'>GET /api/status/{job_id}</font> every 800ms to drive smooth progress bars.<br/>"
        "• <b><font name='Courier'>Dashboard.jsx</font>:</b> The operational command center. Implements a 500ms debounce timer on slider inputs "
        "(-50% to +100% per channel) and horizon toggles (30, 60, 90 days). When predictions arrive, it computes client-side blended aggregations: "
        "Total Expected Revenue, Total Spend, Blended ROAS (Revenue / Spend), and 10% Risk Floor. "
        "Crucially, it computes the aggregate portfolio volatility using the root-sum-square rule: "
        "<b>&sigma;<sub>agg</sub> = &radic;(&sum; &sigma;<sub>i</sub><sup>2</sup>)</b>, generating the blended probability bell curve in the Recharts AreaChart in real time.",
        bullet_style
    ))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 4: ASYNCHRONOUS POLLING & STATE SYNCHRONIZATION
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Asynchronous Polling & System State Machine", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "In production systems, training machine learning models on unpredictable dataset sizes can take anywhere from 5 seconds to 10 minutes. "
        "Handling this over a synchronous HTTP connection is an anti-pattern that leads to connection resets, proxy gateway timeouts (HTTP 504), "
        "and client UI freezes.",
        body_style
    ))
    story.append(Spacer(1, 3))

    seq_data = [
        [
            Paragraph("Step #", table_header),
            Paragraph("Origin / Target", table_header),
            Paragraph("Protocol / Action", table_header),
            Paragraph("Technical Description & Payload", table_header),
        ],
        [
            Paragraph("<b>Step 1</b>", table_cell_bold),
            Paragraph("Client -> Backend", table_cell),
            Paragraph("HTTP POST<br/>(Multipart Form)", table_cell),
            Paragraph("Client sends staged CSVs to <font name='Courier'>/api/upload-and-train</font>.<br/>Payload: binary streams for bing_file, google_file, meta_file.", table_cell),
        ],
        [
            Paragraph("<b>Step 2</b>", table_cell_bold),
            Paragraph("Backend Internal", table_cell),
            Paragraph("ETL & Task Enqueue", table_cell),
            Paragraph("Backend parses data into master DataFrame, generates a UUID4 <font name='Courier'>job_id</font>, enqueues <font name='Courier'>background_training_task</font> on thread pool, and sets status='Pending'.", table_cell),
        ],
        [
            Paragraph("<b>Step 3</b>", table_cell_bold),
            Paragraph("Backend -> Client", table_cell),
            Paragraph("HTTP 200 Response<br/>(Instant Return)", table_cell),
            Paragraph("Returns immediately: <font name='Courier'>{'status': 'Started', 'job_id': 'f47ac10b...', 'channels': ['google', 'meta']}</font>. Zero client wait time.", table_cell),
        ],
        [
            Paragraph("<b>Step 4</b>", table_cell_bold),
            Paragraph("Client -> Backend", table_cell),
            Paragraph("HTTP GET Polling<br/>(Every 800ms)", table_cell),
            Paragraph("Client sets <font name='Courier'>setInterval</font> and queries <font name='Courier'>/api/status/{job_id}</font>. Backend checks volatile <font name='Courier'>training_jobs</font> dictionary and returns progress %.", table_cell),
        ],
        [
            Paragraph("<b>Step 5</b>", table_cell_bold),
            Paragraph("Backend Internal", table_cell),
            Paragraph("Artifact Commit", table_cell),
            Paragraph("Worker finishes training, evaluates R², serializes models to Joblib, writes Parquet, inserts SQLite metadata, sets status='Success'.", table_cell),
        ],
        [
            Paragraph("<b>Step 6</b>", table_cell_bold),
            Paragraph("Client Internal", table_cell),
            Paragraph("Completion Transition", table_cell),
            Paragraph("Client receives status='Success', clears interval timer, queries <font name='Courier'>/api/workspaces</font>, and transitions view to Dashboard with the new models loaded.", table_cell),
        ],
    ]
    t_seq = Table(seq_data, colWidths=[45, 95, 110, 282], repeatRows=1)
    t_seq.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
    ]))
    story.append(t_seq)
    story.append(Spacer(1, 6))

    story.append(callout_box(
        "Interview Question: Why Asynchronous Polling Instead of WebSockets or SSE?",
        "<b>Interview Answer:</b> <i>\"While WebSockets and Server-Sent Events (SSE) provide persistent full-duplex communication, "
        "asynchronous polling was chosen intentionally for three architectural reasons:<br/>"
        "1. <b>Stateless Simplicity:</b> Polling uses standard idempotent HTTP GET requests. There is no stateful TCP connection to manage, "
        "making backend horizontal scaling trivial behind a standard round-robin load balancer.<br/>"
        "2. <b>Infrastructure Resilience:</b> Enterprise proxies, corporate firewalls, and API Gateways (like AWS API Gateway or Cloudflare) "
        "frequently drop idle WebSocket connections or buffer SSE event streams. Standard HTTP polling traverses all proxies seamlessly.<br/>"
        "3. <b>Low Frequency Overhead:</b> The client polls at 800ms intervals over a short training duration (10-30 seconds). "
        "The network overhead of 15-30 lightweight JSON requests is negligible compared to the operational complexity of maintaining a WebSocket connection broker (like Redis Pub/Sub). "
        "In Section 6, I discuss how we would upgrade to Redis + WebSockets as part of enterprise scaling.\"</i>"
    ))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 5: GENAI INTEGRATION & HALLUCINATION DEFENSE
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Generative AI Architecture & Hallucination Defense", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "A common pitfall in modern 'AI' applications is asking an LLM to perform numeric forecasting directly. "
        "Large Language Models are autoregressive next-token predictors; they are notoriously unreliable at mathematical computation, "
        "time-series trend extrapolation, and calculating standard deviations.",
        body_style
    ))
    story.append(Spacer(1, 3))

    genai_box = [
        [
            Paragraph("<b>The 'Calculate First, Interpret Second' Architectural Paradigm</b>", callout_bold),
        ],
        [
            Paragraph(
                "In AdPulse, Google Gemini 2.5 Flash is strictly forbidden from generating or guessing financial figures. "
                "Instead, we implement a strict <b>Compute-Then-Synthesize</b> pipeline:<br/>"
                "<b>1. Deterministic Calculation:</b> Statsmodels and Prophet compute the exact median revenue ($), conservative 10% downside floor ($), "
                "aggregate standard deviation (&sigma;), and spend sensitivity beta coefficients (&beta;).<br/>"
                "<b>2. Structured Injection:</b> The finalized mathematical payload is serialized into a clean JSON structure and injected into a prompt "
                "with an explicitly bounded system instruction.<br/>"
                "<b>3. Strategic Reasoning:</b> Gemini acts as an <i>Executive Marketing Data Scientist</i>. Its job is not to compute, "
                "but to analyze: diagnosing which channel has the highest marginal efficiency, recommending capital reallocation away from saturated channels, "
                "and outlining risk mitigation strategies based on the downside floor.",
                callout_text
            )
        ]
    ]
    t_genai = Table(genai_box, colWidths=[532])
    t_genai.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), EMERALD_LIGHT),
        ('LINELEFT', (0,0), (-1,-1), 3.5, EMERALD),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 9),
        ('RIGHTPADDING', (0,0), (-1,-1), 9),
    ]))
    story.append(t_genai)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>The Exact System Prompt Injected into Gemini:</b>", h3_style))
    prompt_code = """prompt = f\"\"\"
You are an expert marketing data scientist. Below is the output of a forecasting model for a {horizon}-day period.
It includes the predicted median revenue, a conservative 10% lower bound, and the spend coefficient (beta weight,
representing marginal return on ad spend).

Data Payload:
{json.dumps(metrics, indent=2)}

Please provide a clean Markdown executive summary diagnosing channel efficiency, budget optimization strategies
based on the coefficients, and operational risk mitigation. Keep it concise, actionable, and professional.
Do NOT use any code blocks. Focus heavily on actionable financial and strategic recommendations based on the provided metrics.
\"\"\""""
    story.append(code_box(prompt_code))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 6: HOW TO SCALE THIS PROJECT TO ENTERPRISE PRODUCTION
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Enterprise Scaling Strategy (From Prototype to High-Scale SaaS)", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "Interviewers love asking: <i>'This works well for a hackathon or single server, but how would you scale this to 100,000 active companies "
        "processing millions of ad clicks daily?'</i><br/>"
        "Here is the comprehensive, multi-stage enterprise engineering blueprint.",
        body_style
    ))
    story.append(Spacer(1, 4))

    scale_data = [
        [
            Paragraph("Subsystem", table_header),
            Paragraph("Current Architecture (MVP)", table_header),
            Paragraph("Enterprise Production Target (100x Scale)", table_header),
            Paragraph("Engineering Tools & Justification", table_header),
        ],
        [
            Paragraph("<b>Task Queue & Workers</b>", table_cell_bold),
            Paragraph("FastAPI in-process <font name='Courier'>BackgroundTasks</font> (shares web server memory & GIL).", table_cell),
            Paragraph("Distributed asynchronous task workers isolated from the web tier with dead-letter queues and retry semantics.", table_cell),
            Paragraph("<b>Celery / Temporal + Redis / RabbitMQ / AWS SQS</b><br/>Prevents CPU-bound training (Prophet C++ Stan compilation) from starving web threads.", table_cell),
        ],
        [
            Paragraph("<b>Database & Persistence</b>", table_cell_bold),
            Paragraph("Local file-based <font name='Courier'>SQLite (adpulse.db)</font> with write locks.", table_cell),
            Paragraph("Managed Multi-AZ relational DB with connection pooling and automated migrations.", table_cell),
            Paragraph("<b>AWS Aurora PostgreSQL + PgBouncer + Alembic</b><br/>Enables concurrent multi-tenant writes, row-level security (RLS), and point-in-time recovery.", table_cell),
        ],
        [
            Paragraph("<b>Model & Artifact Storage</b>", table_cell_bold),
            Paragraph("Local disk filesystem (<font name='Courier'>/saved_models</font> and <font name='Courier'>/db</font>).", table_cell),
            Paragraph("Centralized Cloud Object Storage + Model Registry with versioning and cryptographic checksums.", table_cell),
            Paragraph("<b>AWS S3 / Google Cloud Storage + MLflow</b><br/>Stateless containers pull models on-demand; complete lineage tracking from training dataset hash to deployment.", table_cell),
        ],
        [
            Paragraph("<b>Model Serving & Inference Caching</b>", table_cell_bold),
            Paragraph("In-memory Joblib models loaded in FastAPI process; computed on every slider move.", table_cell),
            Paragraph("Dedicated low-latency model inference service with distributed caching of common parameter combinations.", table_cell),
            Paragraph("<b>Redis Caching + Triton Inference Server / Ray Serve</b><br/>Caches simulation outputs keyed by <font name='Courier'>hash(job_id:horizon:modifiers)</font>; sub-millisecond response.", table_cell),
        ],
        [
            Paragraph("<b>Big Data ETL & Ingestion</b>", table_cell_bold),
            Paragraph("Manual CSV/Excel upload parsed by Pandas via BytesIO.", table_cell),
            Paragraph("Automated batch & streaming connectors syncing directly from Google Ads API, Meta Graph API, and Bing Ads API.", table_cell),
            Paragraph("<b>Airbyte / Apache Kafka + Apache Spark / DuckDB + dbt</b><br/>Scales from megabyte CSV uploads to gigabytes of daily impression logs without memory exhaustion.", table_cell),
        ],
        [
            Paragraph("<b>Containerization & Orchestration</b>", table_cell_bold),
            Paragraph("Direct Python execution on host OS.", table_cell),
            Paragraph("Multi-stage Docker containers orchestrated via Kubernetes with Horizontal Pod Autoscaling (HPA).", table_cell),
            Paragraph("<b>Docker + Kubernetes (EKS / GKE) + NGINX Ingress</b><br/>Auto-scales web pods based on request rate (RPS) and worker pods based on queue depth.", table_cell),
        ],
        [
            Paragraph("<b>Observability & MLOps</b>", table_cell_bold),
            Paragraph("Console print statements and volatile job dictionary.", table_cell),
            Paragraph("Full-stack telemetry: API metrics, model latency, data drift, and concept drift detection.", table_cell),
            Paragraph("<b>Prometheus + Grafana + Evidently AI / WhyLogs</b><br/>Detects covariate shift when macro ad costs spike; triggers automated model retraining pipelines.", table_cell),
        ],
        [
            Paragraph("<b>Multi-Tenancy & Security</b>", table_cell_bold),
            Paragraph("Open CORS (<font name='Courier'>allow_origins=['*']</font>), no user authentication.", table_cell),
            Paragraph("Enterprise Single Sign-On (SSO), JWT bearer tokens, Role-Based Access Control (RBAC), KMS encryption.", table_cell),
            Paragraph("<b>OAuth2 / OIDC + Auth0 + AWS KMS + TLS 1.3</b><br/>Guarantees strict tenant data isolation; all marketing data encrypted at rest and in transit.", table_cell),
        ],
    ]
    t_scale = Table(scale_data, colWidths=[90, 110, 155, 177], repeatRows=1)
    t_scale.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
    ]))
    story.append(t_scale)
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 7: TOP 10 TOUGH INTERVIEW QUESTIONS & MODEL ANSWERS
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Top 10 Technical Interview Questions & Model Answers", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "These are the most challenging technical questions an interviewer can ask about this system, along with word-for-word "
        "high-scoring answers demonstrating senior-level systems thinking.",
        body_style
    ))
    story.append(Spacer(1, 4))

    qa_list = [
        (
            "Q1: Walk me through the end-to-end architecture of AdPulse.",
            "<b>Answer:</b> <i>\"AdPulse is built on a decoupled, 5-tier architecture. On the frontend, React 19 and Tailwind provide an interactive interface "
            "with Recharts for dynamic statistical visualization. The frontend communicates with a FastAPI asynchronous backend. "
            "When ad campaign CSVs are uploaded, the backend streams the bytes through an in-memory ETL pipeline that normalizes heterogeneous schemas "
            "(Google micro-costs, Meta dates, Bing timestamps). It then dispatches training to a background worker, returning a job ID instantly. "
            "The training engine dynamically chooses between Meta Prophet (for large datasets >10k rows) and Statsmodels Quantile Regression (with Fourier seasonality for smaller datasets). "
            "Models are persisted in a hybrid layer—metadata in SQLite, model binaries in Joblib, and historical time-series in Apache Parquet. "
            "Finally, an interactive What-If simulation slider recalculates revenue distributions on the fly, feeding hard econometric beta weights into Google Gemini 2.5 Flash "
            "for automated executive decision support.\"</i>"
        ),
        (
            "Q2: Why did you use Quantile Regression alongside Prophet instead of deep learning (LSTM/Transformers) or XGBoost?",
            "<b>Answer:</b> <i>\"In marketing analytics, deep learning models like LSTMs or Temporal Fusion Transformers require tens of thousands of time-series steps "
            "to converge without severe overfitting. Most ad campaigns only have a few months or years of weekly data (50 to 200 data points). "
            "XGBoost is non-parametric and struggles to extrapolate linear trends outside its training envelope. "
            "Prophet was chosen for larger datasets because its generalized additive structure explicitly handles US holidays, trend changepoints, and multiplicative seasonality. "
            "For smaller datasets, Statsmodels Quantile Regression is statistically superior: it doesn't just predict the conditional mean (E[Y|X]) using MSE; "
            "it minimizes the pinball loss across specific percentiles. By training both a 50th percentile (median) and 10th percentile model, we provide a mathematically rigorous "
            "downside risk floor that lets finance executives plan for worst-case drawdowns.\"</i>"
        ),
        (
            "Q3: How are your machine learning models stored, versioned, and loaded?",
            "<b>Answer:</b> <i>\"I implemented a hybrid persistence pattern in persistence.py that separates relational metadata from heavy binary objects. "
            "We use SQLite as our metadata registry, tracking dataset uploads, job UUIDs, model types, R² validation scores, and absolute storage paths. "
            "The actual fitted Python model objects are serialized directly to disk using Joblib, which is heavily optimized for NumPy array structures. "
            "Historical time-series are stored in Apache Parquet using PyArrow, giving us high compression and preserving exact schema types. "
            "When the FastAPI server starts, a lifecycle event automatically restores the latest active models into memory. "
            "Furthermore, because every training run generates a unique job_id, our load_workspace(job_id) function enables historical run replay, "
            "allowing users to compare past models directly from the frontend sidebar.\"</i>"
        ),
        (
            "Q4: What were the most critical engineering challenges you encountered, and how did you resolve them?",
            "<b>Answer:</b> <i>\"The top four engineering hurdles were:<br/>"
            "1. <b>HTTP Request Timeouts:</b> Initial synchronous model training blocked the server event loop. I resolved this by decoupling training into FastAPI BackgroundTasks, "
            "returning an immediate 200 OK with a job ID, and establishing an asynchronous polling state machine on the frontend.<br/>"
            "2. <b>Dirty Data Ingestion:</b> Ad exports from Google, Meta, and Bing feature completely incompatible column naming and unit scales (e.g. Google micros vs Meta dollars). "
            "I built a defensive ETL pipeline in feature_engineering.py with channel-specific extractors and automated type coercion.<br/>"
            "3. <b>Preventing LLM Hallucinations:</b> Asking an LLM to predict revenue from raw data leads to false numbers. I enforced a 'Compute First, Synthesize Second' architecture "
            "where deterministic Python models calculate all hard metrics first, and Gemini 2.5 Flash is strictly tasked with strategic business interpretation.<br/>"
            "4. <b>Rendering Statistical Math in the UI:</b> Standard charting libraries don't natively draw continuous probability bell curves. I derived the implied standard deviation "
            "from the quantile spread (&sigma; = (&mu; - floor)/1.282), computed a 50-point Gaussian PDF in NumPy, and formatted it into a normalized JSON array for Recharts.\"</i>"
        ),
        (
            "Q5: How do you mathematically derive the probability distribution curve and implied volatility?",
            "<b>Answer:</b> <i>\"Our Quantile Regression model outputs two deterministic values: the 50th percentile median prediction (&mu;) and the 10th percentile conservative lower bound (L<sub>10%</sub>). "
            "Under the properties of a standard normal distribution, the 10th percentile sits at approximately z = -1.282 standard deviations below the mean (P(Z &le; -1.282) = 0.10). "
            "Therefore, the distance between the median and lower bound represents 1.282&sigma;. "
            "We solve for implied standard deviation directly: &sigma; = (&mu; - L<sub>10%</sub>) / 1.282. "
            "Once &sigma; is known, we evaluate the Gaussian probability density function f(x) = (1 / (&sigma;&radic;(2&pi;))) &middot; exp(-0.5 &middot; ((x - &mu;)/&sigma;)<sup>2</sup>) "
            "across 50 discrete points spanning &mu; &plusmn; 3&sigma;, normalize the area to 100%, and deliver the curve data directly to the frontend AreaChart.\"</i>"
        ),
        (
            "Q6: Why did you use Fourier terms (sin_year, cos_year) in Quantile Regression?",
            "<b>Answer:</b> <i>\"When aggregating daily ad spend data into weekly intervals on smaller datasets, you often have fewer than 100 rows. "
            "If you try to model annual seasonality using 12 monthly dummy variables or 52 weekly indicators, you consume too many degrees of freedom and cause severe overfitting. "
            "Instead, I used first-order Fourier harmonic decomposition: sin(2&pi; &middot; dayofyear / 365.25) and cos(2&pi; &middot; dayofyear / 365.25). "
            "These two continuous trigonometric features smoothly capture the annual cyclical cycle (like summer surges and Q4 holiday spikes) "
            "using only two regression parameters, preserving statistical degrees of freedom and preventing multicollinearity.\"</i>"
        ),
        (
            "Q7: What is the beta coefficient in your model output, and how does it drive decision-making?",
            "<b>Answer:</b> <i>\"The beta weight (&beta;) is the partial derivative of revenue with respect to ad spend: &beta; = &part;Revenue / &part;Spend. "
            "In economic terms, it represents the <b>Marginal Return on Ad Spend (mROAS)</b>—how much additional revenue the business generates for every extra $1 spent on that channel. "
            "If Google has a &beta; = 2.4 and Meta has a &beta; = 1.1, an executive should reallocate capital from Meta to Google because Google delivers more than double the marginal yield. "
            "We pass these exact beta weights to Gemini 2.5 Flash, which uses them to diagnose channel saturation and generate specific budget reallocation recommendations.\"</i>"
        ),
        (
            "Q8: How does the system handle concurrent user requests and database locking?",
            "<b>Answer:</b> <i>\"In our current architecture, SQLite uses file-level locking. For read-heavy operations (loading models and historical data), "
            "SQLite handles concurrent readers easily. For write operations during training, our background task acquires a connection, commits in a single transaction, "
            "and immediately closes the connection. However, to scale this to enterprise production, SQLite is the wrong tool. "
            "As detailed in our scaling strategy, we would migrate to Amazon Aurora PostgreSQL with PgBouncer connection pooling and Read Replicas, "
            "completely eliminating database contention and enabling multi-region concurrent writes.\"</i>"
        ),
        (
            "Q9: What happens if an API user uploads a corrupted file or the LLM API fails?",
            "<b>Answer:</b> <i>\"We implemented defensive error boundaries across all layers: "
            "In data_ingestion.py, file parsing is wrapped in try-except blocks that raise structured HTTP 400 Bad Request errors with precise failure reasons. "
            "Missing numeric cells are coerced and filled with 0, and dates that fail parsing are dropped safely rather than crashing the script. "
            "In the GenAI layer (/api/interpret), if the GEMINI_API_KEY is missing or the external Google API experiences rate-limiting or network timeouts, "
            "the endpoint catches the exception, logs it, and returns a clean fallback markdown message. "
            "The frontend remains fully functional; the user can still interact with all numerical forecasts, sliders, and charts even if the LLM is temporarily unavailable.\"</i>"
        ),
        (
            "Q10: If you had another two weeks to work on AdPulse, what would you re-architect?",
            "<b>Answer:</b> <i>\"I would focus on three production enhancements:<br/>"
            "1. <b>Decoupled Worker Infrastructure:</b> Replace FastAPI's in-process BackgroundTasks with Celery or Temporal backed by Redis, "
            "allowing ML training to scale independently on dedicated GPU/high-memory compute nodes.<br/>"
            "2. <b>Direct OAuth API Integrations:</b> Build direct OAuth connectors to the Google Ads API, Meta Marketing API, and Microsoft Advertising API "
            "so users don't have to manually export CSVs—data would sync automatically every night.<br/>"
            "3. <b>Multi-Channel Saturation Curves (Hill Functions):</b> Enhance the linear spend regressor with a non-linear Hill saturation function "
            "(Revenue = S<sup>n</sup> / (K<sup>n</sup> + S<sup>n</sup>)), which models the point of diminishing returns where increasing ad spend no longer drives incremental sales.\"</i>"
        ),
    ]

    for q, a in qa_list:
        qa_card = [
            [Paragraph(f"<b>{q}</b>", h3_style)],
            [Paragraph(a, body_style)]
        ]
        t_qa = Table(qa_card, colWidths=[532])
        t_qa.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), CARD_BG),
            ('BOX', (0,0), (-1,-1), 0.5, BORDER),
            ('LINELEFT', (0,0), (-1,-1), 3, ACCENT_VIBRANT),
            ('TOPPADDING', (0,0), (-1,-1), 4.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4.5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(t_qa)
        story.append(Spacer(1, 5))

    # ------------------------------------------------------------------
    # SECTION 8: PROJECT QUICK-REFERENCE & TERMINAL CHEAT SHEET
    # ------------------------------------------------------------------
    story.append(Paragraph("8. Project Quick-Reference & Terminal Cheat Sheet", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "A quick reference for the terminal commands and API contract to spin up, test, and demonstrate the project during a live technical screen.",
        body_style
    ))
    story.append(Spacer(1, 3))

    cmd_box = """# 1. Start the FastAPI Backend (Port 8000)
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 2. Start the React Frontend Development Server (Port 5173)
cd frontend
npm run dev

# 3. Test Health & Workspace Listing via cURL
curl -X GET http://localhost:8000/api/workspaces

# 4. Trigger Model Simulation Forecast via cURL
curl -X POST http://localhost:8000/api/forecast \\
  -H "Content-Type: application/json" \\
  -d '{"horizon_days": 30, "budget_modifiers": {"google": 10, "meta": -15, "bing": 0}}'"""
    story.append(code_box(cmd_box))
    story.append(Spacer(1, 6))

    # API Endpoint Summary Table
    api_summary_data = [
        [
            Paragraph("Method & Endpoint", table_header),
            Paragraph("Request Type / Payload", table_header),
            Paragraph("Response Format", table_header),
            Paragraph("Status & Purpose", table_header),
        ],
        [
            Paragraph("<font name='Courier-Bold'>POST /api/upload-and-train</font>", table_cell_bold),
            Paragraph("Multipart form: <font name='Courier'>bing_file, google_file, meta_file</font>", table_cell),
            Paragraph("<font name='Courier'>{'status': 'Started', 'job_id': '...'}</font>", table_cell),
            Paragraph("200 OK. Enqueues background training task.", table_cell),
        ],
        [
            Paragraph("<font name='Courier-Bold'>GET /api/status/{job_id}</font>", table_cell_bold),
            Paragraph("URL Path parameter: <font name='Courier'>job_id</font>", table_cell),
            Paragraph("<font name='Courier'>{'status': 'Training', 'progress': 60}</font>", table_cell),
            Paragraph("200 / 404. Polled by frontend at 800ms intervals.", table_cell),
        ],
        [
            Paragraph("<font name='Courier-Bold'>POST /api/forecast</font>", table_cell_bold),
            Paragraph("JSON: <font name='Courier'>horizon_days, budget_modifiers, job_id</font>", table_cell),
            Paragraph("JSON dictionary of channels with median, 10% floor, beta, curve", table_cell),
            Paragraph("200 OK. Drives real-time simulation graphs.", table_cell),
        ],
        [
            Paragraph("<font name='Courier-Bold'>POST /api/interpret</font>", table_cell_bold),
            Paragraph("JSON: <font name='Courier'>{'payload': {'horizon_days', 'metrics'}}</font>", table_cell),
            Paragraph("<font name='Courier'>{'markdown': '### Executive Summary...'}</font>", table_cell),
            Paragraph("200 OK. Calls Google Gemini 2.5 Flash.", table_cell),
        ],
        [
            Paragraph("<font name='Courier-Bold'>GET /api/workspaces</font>", table_cell_bold),
            Paragraph("None (standard GET)", table_cell),
            Paragraph("JSON Array of runs with job_id, timestamp, channels, metrics", table_cell),
            Paragraph("200 OK. Populates left sidebar workspace switcher.", table_cell),
        ],
        [
            Paragraph("<font name='Courier-Bold'>GET /api/models</font>", table_cell_bold),
            Paragraph("None (standard GET)", table_cell),
            Paragraph("JSON Array of individual channel model records from SQLite", table_cell),
            Paragraph("200 OK. Audits model registry metadata.", table_cell),
        ],
    ]
    t_api = Table(api_summary_data, colWidths=[120, 140, 142, 130], repeatRows=1)
    t_api.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY),
        ('BOX', (0,0), (-1,-1), 0.75, BORDER),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, CARD_BG]),
    ]))
    story.append(t_api)
    story.append(Spacer(1, 10))

    # ------------------------------------------------------------------
    # SECTION 9: WHITEBOARD ARCHITECTURE FLOW & LIVE DEMO SCRIPT
    # ------------------------------------------------------------------
    story.append(Paragraph("9. System Design Whiteboard Flow & 3-Minute Live Demo Script", h1_style))
    story.append(section_divider())

    story.append(Paragraph(
        "<b>Whiteboard Architecture Diagram:</b> If the interviewer asks you to draw the architecture on a whiteboard, draw this exact 5-tier schema:",
        body_style
    ))
    story.append(Spacer(1, 3))

    whiteboard_ascii = """+----------------------------------------------------------------------------------------------------+
|                                      PRESENTATION CLIENT TIER                                      |
|  [ React 19 SPA ]  <--->  [ Axios HTTP Client ]  <--->  [ Recharts Probability Density AreaChart ]  |
+----------------------------------------------------------------------------------------------------+
                                      |  (HTTP REST / Polling)
                                      v
+----------------------------------------------------------------------------------------------------+
|                                    API GATEWAY & ROUTING TIER                                      |
|  [ FastAPI (Uvicorn) ] ---> In-Memory Cache (trained_models, historical_data, training_jobs)       |
+----------------------------------------------------------------------------------------------------+
          | (Enqueue Task)                                             | (Inference Request)
          v                                                            v
+---------------------------------------+    +-------------------------------------------------------+
|        ASYNC WORKER TIER              |    |              PREDICTIVE ML ENGINE                     |
|  [ BackgroundTasks / Celery Worker ]  |    |  Adaptive Router:                                     |
|  - In-Memory BytesIO ETL              |    |  - If N > 10,000 : Meta Prophet (Holiday + Spend Reg) |
|  - Channel Feature Normalization      |    |  - If N <= 10,000: QuantReg (q=0.5 Median, q=0.1 Floor)|
|  - Train/Test Split & 80/20 R^2 Eval  |    |  - Fourier Seasonality: sin(2*pi*t/T), cos(2*pi*t/T)  |
|  - Gaussian Density Curve Generation  |    |  - Outputs: Beta Weights (mROAS) + Implied Sigma      |
+---------------------------------------+    +-------------------------------------------------------+
          | (Persist Artifacts)                                        | (Hard Metrics JSON)
          v                                                            v
+---------------------------------------+    +-------------------------------------------------------+
|       HYBRID PERSISTENCE TIER         |    |              COGNITIVE REASONING TIER                 |
|  - SQLite (adpulse.db) : Metadata     |    |  [ Google Gemini 2.5 Flash via google-genai ]         |
|  - Joblib (/saved_models): Binaries   |    |  - Strictly forbidden from calculating math           |
|  - Parquet (/db): Compressed History  |    |  - Synthesizes C-level Markdown Strategic Insights    |
+---------------------------------------+    +-------------------------------------------------------+"""
    story.append(code_box(whiteboard_ascii))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>The 3-Minute Live Technical Demo Script (If Asked to Screen-Share):</b>", h2_style))
    story.append(Paragraph(
        "<b>Step 1 — Architecture Verification:</b> Start both servers in separate terminal panes (<font name='Courier'>uvicorn main:app --port 8000</font> and <font name='Courier'>npm run dev</font>). "
        "Point out that on backend startup, <font name='Courier'>@app.on_event(\"startup\")</font> automatically initializes SQLite and restores prior trained models.<br/>"
        "<b>Step 2 — Data Staging:</b> Open the browser to <font name='Courier'>localhost:5173</font>. Click the 'Training Pipeline' tab. Show the three distinct channel cards "
        "(Bing Ads, Google Ads, Meta Ads). Drag and drop <font name='Courier'>google_ads_campaign_stats.csv</font> (~1.95MB) and <font name='Courier'>meta_ads_campaign_stats.csv</font> (~469KB).<br/>"
        "<b>Step 3 — Non-Blocking Training & Polling:</b> Click 'Launch Training Pipeline'. Point to the network tab: explain that the POST request returns an instant 200 OK with a UUID job_id, "
        "and the frontend immediately begins polling <font name='Courier'>/api/status/{job_id}</font> every 800ms. Highlight the live progress bar advancing from 0% to 100% without freezing the UI.<br/>"
        "<b>Step 4 — Workspace Versioning:</b> When training hits 100%, show how the app automatically transitions to the 'Forecasting' tab and adds a new 'Model Run' badge to the left sidebar "
        "with active channels and $R^2$ validation scores.<br/>"
        "<b>Step 5 — What-If Simulation:</b> Adjust the Google slider to +25% and Meta to -15%. Explain that a 500ms debounce prevents request spamming, "
        "and observe how Expected Blended Revenue, Blended ROAS, and the 10% Risk Floor recalculate in real-time while the Recharts AreaChart smoothly redraws the continuous probability curve.<br/>"
        "<b>Step 6 — GenAI Decision Support:</b> Scroll down to the AI Executive Insights section. Explain that Gemini 2.5 Flash receives the hard beta weights (e.g. Google $\\beta = 1.84$ vs Meta $\\beta = 0.92$) "
        "and generates actionable executive recommendations on budget reallocation and risk mitigation without any hallucinated numbers.",
        body_style
    ))
    story.append(Spacer(1, 8))

    # Concluding Sign-off Callout
    final_card = [
        [Paragraph("<b>Final Interview Mindset: Deliver with Conviction & Rigor</b>", callout_bold)],
        [Paragraph(
            "<i>Remember: You did not just write code for a hackathon; you engineered an end-to-end econometric platform. "
            "You solved real financial risks (downside variance), tackled messy real-world data normalization, built non-blocking asynchronous architectures, "
            "and utilized GenAI responsibly as an interpreter rather than a hallucinating calculator. "
            "Own your architectural decisions, explain your trade-offs clearly, and walk through the scaling blueprint with conviction. You've got this!</i>",
            callout_text
        )]
    ]
    t_final = Table(final_card, colWidths=[532])
    t_final.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), ACCENT_LIGHT),
        ('LINELEFT', (0,0), (-1,-1), 4, ACCENT_VIBRANT),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_final)

    # Build the document using the NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {output_path}")

if __name__ == "__main__":
    out_file = os.path.abspath("AdPulse_Project_Interview_Guide.pdf")
    generate_interview_pdf(out_file)
