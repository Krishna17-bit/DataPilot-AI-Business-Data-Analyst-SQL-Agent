APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg: #f8fafc;
    --panel: #ffffff;
    --panel-2: #ffffff;
    --text: #0f172a;
    --muted: #475569;
    --border: #e2e8f0;
    --orange: #6366f1; /* Indigo SaaS Primary */
    --orange-hover: #4f46e5;
    --blue: #0ea5e9;
    --blue-hover: #0284c7;
    --danger: #ef4444;
    --warn: #f59e0b;
    --ok: #10b981;
}

/* Base application wrapper background overrides */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

[data-testid="stHeader"] {
    background: rgba(248, 250, 252, 0.8) !important;
    backdrop-filter: blur(8px);
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1400px !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 2px 0 10px rgba(0,0,0,0.02);
}

[data-testid="stSidebar"] * {
    color: var(--text) !important;
}

h1, h2, h3, h4, h5, h6, p, li, label, strong {
    color: var(--text) !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] strong {
    color: var(--text) !important;
}

.small-muted {
    color: var(--muted) !important;
    font-size: .88rem;
    line-height: 1.5;
}

/* White Hero banner styled like a dashboard overview card */
.hero {
    border: 1px solid var(--border);
    background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 4px 20px rgba(99, 102, 241, 0.04);
}

.hero-title {
    color: var(--text) !important;
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -.03em;
    margin-bottom: 6px;
}

.hero-subtitle {
    color: var(--muted) !important;
    font-size: 0.98rem;
    line-height: 1.6;
    max-width: 950px;
}

/* UI Panel Card elements */
.panel {
    border: 1px solid var(--border);
    background: var(--panel);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
}

.panel * {
    color: var(--text) !important;
}

/* Metric Cards */
.metric-card {
    border: 1px solid var(--border);
    background: var(--panel-2);
    border-radius: 12px;
    padding: 16px;
    min-height: 100px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02), 0 1px 2px rgba(0,0,0,0.03);
    transition: transform 0.2s, box-shadow 0.2s;
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
}

.metric-card * {
    color: var(--text) !important;
}

.metric-label {
    color: var(--muted) !important;
    font-size: .84rem;
    font-weight: 600;
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.metric-value {
    color: var(--text) !important;
    font-size: 1.8rem;
    font-weight: 750;
    letter-spacing: -.03em;
}

.metric-note {
    color: var(--muted) !important;
    font-size: .8rem;
    margin-top: 6px;
}

/* Status Badges & Pills */
.status-pill {
    display: inline-block;
    border: 1px solid var(--border);
    background: #f8fafc;
    color: var(--text) !important;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: .82rem;
    font-weight: 500;
    margin: 2px 4px 2px 0;
}

.pill-danger {
    border-color: #fee2e2;
    background-color: #fef2f2;
    color: var(--danger) !important;
}

.pill-warn {
    border-color: #fef3c7;
    background-color: #fffbeb;
    color: var(--warn) !important;
}

.pill-ok {
    border-color: #d1fae5;
    background-color: #ecfdf5;
    color: var(--ok) !important;
}

.evidence {
    border-left: 3px solid var(--blue);
    background: #f8fafc;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 8px 0;
    color: var(--text) !important;
}

.evidence b {
    color: var(--text) !important;
}

/* Streamlit Button Overrides */
.stButton > button {
    background: var(--orange) !important;
    color: #ffffff !important;
    border: 1px solid var(--orange) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    min-height: 40px !important;
    box-shadow: 0 4px 6px -1px rgba(99, 102, 241, 0.1) !important;
    transition: all 0.2s !important;
}

.stButton > button:hover {
    background: var(--orange-hover) !important;
    border-color: var(--orange-hover) !important;
    color: #ffffff !important;
    transform: translateY(-1px);
}

.stButton > button p, .stButton > button span, .stButton > button div {
    color: #ffffff !important;
    font-weight: 600 !important;
}

.stDownloadButton > button {
    background: #ffffff !important;
    color: var(--orange) !important;
    border: 1px solid var(--orange) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    min-height: 40px !important;
    transition: all 0.2s !important;
}

.stDownloadButton > button:hover {
    background: var(--orange) !important;
    color: #ffffff !important;
    transform: translateY(-1px);
}

.stDownloadButton > button p, .stDownloadButton > button span, .stDownloadButton > button div {
    color: var(--orange) !important;
    font-weight: 600 !important;
}

.stDownloadButton > button:hover p, .stDownloadButton > button:hover span, .stDownloadButton > button:hover div {
    color: #ffffff !important;
}

/* File Uploader styling */
[data-testid="stFileUploader"] section, [data-testid="stFileUploaderDropzone"] {
    background: #ffffff !important;
    border: 1px dashed #cbd5e1 !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] section *, [data-testid="stFileUploaderDropzone"] * {
    color: var(--text) !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: var(--orange) !important;
    color: #ffffff !important;
    border-radius: 6px !important;
}

/* Forms & Text Fields */
.stTextInput input, .stTextArea textarea, .stNumberInput input {
    background: #ffffff !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: #94a3b8 !important;
}

.stSelectbox div[data-baseweb="select"] > div, .stMultiSelect div[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
    border-radius: 8px !important;
}

.stSelectbox *, .stMultiSelect *, .stCheckbox *, .stSlider *, .stRadio * {
    color: var(--text) !important;
}

/* Custom Styled Tables for Light Mode */
.dark-table-scroll {
    width: 100%;
    overflow: auto;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: #ffffff;
    margin-top: 12px;
    margin-bottom: 18px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.01);
}

.dark-table-scroll table {
    width: 100%;
    border-collapse: collapse;
    background: #ffffff !important;
    color: var(--text) !important;
    font-size: .9rem;
}

.dark-table-scroll thead tr {
    background: #f8fafc !important;
}

.dark-table-scroll th {
    color: var(--text) !important;
    background: #f8fafc !important;
    border-bottom: 1px solid var(--border) !important;
    padding: 10px 12px;
    text-align: left;
    font-weight: 700;
    position: sticky;
    top: 0;
    z-index: 1;
    white-space: nowrap;
}

.dark-table-scroll td {
    color: var(--muted) !important;
    background: #ffffff !important;
    border-bottom: 1px solid #f1f5f9 !important;
    padding: 9px 12px;
    vertical-align: middle;
}

.dark-table-scroll tr:hover td {
    background: #f1f5f9 !important;
}

/* Tabs Redesign */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 6px;
}

.stTabs [data-baseweb="tab"] {
    background: #f1f5f9 !important;
    border-radius: 6px !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    padding: 6px 14px !important;
    font-weight: 600 !important;
}

.stTabs [data-baseweb="tab"] p, .stTabs [data-baseweb="tab"] span, .stTabs [data-baseweb="tab"] div {
    color: var(--text) !important;
    font-weight: 600 !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background: var(--orange) !important;
    border-color: var(--orange) !important;
    color: #ffffff !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] p,
.stTabs [data-baseweb="tab"][aria-selected="true"] span,
.stTabs [data-baseweb="tab"][aria-selected="true"] div {
    color: #ffffff !important;
    font-weight: 700 !important;
}

[data-testid="stAlert"] {
    background: #f8fafc !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}

[data-testid="stAlert"] * {
    color: var(--text) !important;
}

.streamlit-expanderHeader {
    background: #f8fafc !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

.streamlit-expanderHeader * {
    color: var(--text) !important;
}

code, pre {
    color: #0f172a !important;
    background: #f1f5f9 !important;
}

hr {
    border-color: var(--border) !important;
}

a {
    color: var(--orange) !important;
}

[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: var(--muted) !important;
}

#MainMenu, footer {
    visibility: hidden;
}
</style>
"""
