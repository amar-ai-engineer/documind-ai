"""
DocuMind - Intelligent Document Processing System
Upload invoices, receipts, or contracts and get structured data out.
"""

import streamlit as st
import json
import pandas as pd
import time

from src.ocr import extract_text
from src.classifier import classify_document
from src.parser import extract_with_regex
from src.extractor import extract_with_llm
from src.utils import is_supported_file


# ---------- Page Config ----------
st.set_page_config(
    page_title="DocuMind - Smart Document Processing",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Custom CSS ----------
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #0f0f1a;
    }

    /* Headers */
    h1, h2, h3 {
        color: #e4e4e7 !important;
    }

    /* Metric cards */
    .metric-card {
        background: #16161f;
        border: 1px solid #27272a;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #818cf8;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #a1a1aa;
        margin-top: 4px;
    }

    /* Result box */
    .result-box {
        background: #16161f;
        border: 1px solid #27272a;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }

    /* Status badge */
    .badge-success {
        background: rgba(34, 197, 94, 0.15);
        color: #22c55e;
        padding: 4px 12px;
        border-radius: 100px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .badge-info {
        background: rgba(99, 102, 241, 0.15);
        color: #818cf8;
        padding: 4px 12px;
        border-radius: 100px;
        font-size: 0.85rem;
        font-weight: 600;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* File uploader */
    .stFileUploader > div > div {
        background: #16161f;
        border: 2px dashed #3f3f46;
        border-radius: 12px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: #16161f;
        border-radius: 8px;
        padding: 8px 16px;
        color: #a1a1aa;
    }
    .stTabs [aria-selected="true"] {
        background: #6366f1 !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        help="Get a free key at https://aistudio.google.com/apikey"
    )
    if api_key:
        import os
        os.environ["GOOGLE_API_KEY"] = api_key

    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("""
    1. **Upload** a document (PDF or image)
    2. **OCR** extracts the raw text
    3. **Classifier** identifies the document type
    4. **AI** pulls out structured data
    5. **Download** as JSON or CSV
    """)

    st.markdown("---")
    st.markdown("### Supported formats")
    st.markdown("PDF, PNG, JPG, JPEG, TIFF, BMP, WEBP")

    st.markdown("---")
    st.markdown(
        "<p style='color: #71717a; font-size: 0.8rem;'>"
        "Built by Amar Ismail<br>"
        "<a href='https://github.com/amar-ai-engineer' target='_blank'>GitHub</a> | "
        "<a href='https://linkedin.com/in/amar-ai-engineer' target='_blank'>LinkedIn</a>"
        "</p>",
        unsafe_allow_html=True
    )


# ---------- Header ----------
st.markdown("# 📄 DocuMind")
st.markdown(
    "*Upload invoices, receipts, or contracts — get structured data in seconds.*"
)
st.markdown("")


# ---------- File Upload ----------
uploaded_file = st.file_uploader(
    "Drop your document here",
    type=["pdf", "png", "jpg", "jpeg", "tiff", "bmp", "webp"],
    help="Supports invoices, receipts, contracts, and other business documents"
)

if uploaded_file is not None:
    filename = uploaded_file.name
    file_bytes = uploaded_file.read()

    if not is_supported_file(filename):
        st.error(f"Sorry, can't process .{filename.split('.')[-1]} files. Try PDF or image.")
        st.stop()

    # ---------- Processing Pipeline ----------
    st.markdown("---")

    # Step 1: OCR
    with st.spinner("Reading document..."):
        start_time = time.time()
        try:
            raw_text = extract_text(file_bytes, filename)
            ocr_time = round(time.time() - start_time, 2)
        except Exception as e:
            st.error(f"Couldn't read this document: {str(e)}")
            st.stop()

    if not raw_text or len(raw_text.strip()) < 10:
        st.warning("Couldn't extract much text from this document. The image might be too blurry or the PDF might be empty.")
        st.stop()

    # Step 2: Classify
    with st.spinner("Figuring out document type..."):
        classification = classify_document(raw_text)
        doc_type = classification["doc_type"]
        confidence = classification["confidence"]

    # Step 3: Regex extraction (always runs - it's our safety net)
    regex_results = extract_with_regex(raw_text)

    # Step 4: LLM extraction (if API key provided)
    llm_results = None
    if api_key:
        with st.spinner("AI is extracting structured data..."):
            start_llm = time.time()
            llm_results = extract_with_llm(raw_text, doc_type)
            llm_time = round(time.time() - start_llm, 2)
    else:
        llm_time = 0

    # ---------- Results Display ----------

    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{doc_type.title()}</div>'
            f'<div class="metric-label">Document Type</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{len(raw_text.split())}</div>'
            f'<div class="metric-label">Words Extracted</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{ocr_time}s</div>'
            f'<div class="metric-label">OCR Time</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with col4:
        status = "Ready" if llm_results and llm_results["status"] == "success" else "Regex Only"
        color = "badge-success" if status == "Ready" else "badge-info"
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value"><span class="{color}">{status}</span></div>'
            f'<div class="metric-label">Extraction Status</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("")

    # Tabbed results
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Extracted Data",
        "📝 Raw Text",
        "🔍 Regex Results",
        "📥 Download"
    ])

    # Tab 1: Main extracted data
    with tab1:
        if llm_results and llm_results["status"] == "success":
            st.markdown(f"**Extracted by:** Gemini AI in {llm_time}s")
            data = llm_results["data"]

            # Show as formatted JSON
            st.json(data)

            # If there are line items, show as table
            items_key = None
            for key in ["line_items", "items"]:
                if key in data and isinstance(data[key], list) and data[key]:
                    items_key = key
                    break

            if items_key:
                st.markdown("#### Line Items")
                df = pd.DataFrame(data[items_key])
                st.dataframe(df, use_container_width=True)

        elif llm_results and llm_results["status"] == "partial":
            st.warning("AI returned data but couldn't parse it cleanly. Showing raw response.")
            st.code(llm_results["data"].get("raw_response", "No response"), language="text")

        elif not api_key:
            st.info(
                "Add your free Gemini API key in the sidebar for AI-powered extraction. "
                "Without it, you'll only see regex results."
            )
            st.markdown("**Regex extraction found:**")
            st.json(regex_results)

        else:
            st.error(f"AI extraction failed: {llm_results.get('error', 'Unknown error')}")
            st.markdown("**Falling back to regex results:**")
            st.json(regex_results)

    # Tab 2: Raw OCR text
    with tab2:
        st.markdown(f"**Document type:** {doc_type.title()} (confidence: {confidence})")
        st.text_area("Extracted text", raw_text, height=400)

    # Tab 3: Regex results
    with tab3:
        st.markdown("These fields were found using pattern matching (no AI needed):")
        for key, value in regex_results.items():
            if value:
                st.markdown(f"**{key.replace('_', ' ').title()}:** {value}")

    # Tab 4: Downloads
    with tab4:
        col_a, col_b = st.columns(2)

        # JSON download
        with col_a:
            if llm_results and llm_results["status"] == "success":
                download_data = llm_results["data"]
            else:
                download_data = regex_results

            json_str = json.dumps(download_data, indent=2)
            st.download_button(
                "Download JSON",
                json_str,
                file_name=f"{filename.rsplit('.', 1)[0]}_extracted.json",
                mime="application/json"
            )

        # CSV download (if there are line items)
        with col_b:
            if llm_results and llm_results["status"] == "success":
                data = llm_results["data"]
                for key in ["line_items", "items"]:
                    if key in data and isinstance(data[key], list) and data[key]:
                        df = pd.DataFrame(data[key])
                        csv = df.to_csv(index=False)
                        st.download_button(
                            "Download CSV (Items)",
                            csv,
                            file_name=f"{filename.rsplit('.', 1)[0]}_items.csv",
                            mime="text/csv"
                        )
                        break

        # Raw text download
        st.download_button(
            "Download Raw Text",
            raw_text,
            file_name=f"{filename.rsplit('.', 1)[0]}_text.txt",
            mime="text/plain"
        )

else:
    # Show sample/placeholder when no file uploaded
    st.markdown("")
    st.markdown("### What DocuMind can do")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            '<div class="metric-card">'
            '<div class="metric-value">📄</div>'
            '<div class="metric-label">Invoices<br>Vendor, amounts, line items, dates</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            '<div class="metric-card">'
            '<div class="metric-value">🧾</div>'
            '<div class="metric-label">Receipts<br>Store, items, total, payment method</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            '<div class="metric-card">'
            '<div class="metric-value">📋</div>'
            '<div class="metric-label">Contracts<br>Parties, dates, terms, value</div>'
            '</div>',
            unsafe_allow_html=True
        )
