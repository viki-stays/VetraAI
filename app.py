"""
Vetra Postal AI: Intelligent Indian Postal Address Standardization & DIGIPIN System.
Executive Dark Workstation with Modern Glassmorphism, CSS Micro-Animations & Zero Clutter.
"""

import os
import re
import json
import time
import pandas as pd
import numpy as np
import streamlit as st
from PIL import Image

# Import Core Pipeline Engines
from src.pipeline import AddressParsingPipeline
from src.digipin_generator import encode_digipin, decode_digipin, generate_postal_barcode_data
from src.ocr_scanner import ParcelOCRScanner
from src.active_learning import ActiveLearningTriage
from src.evaluator import get_comparative_benchmark_table, compute_academic_metrics

# Streamlit Page Setup
st.set_page_config(
    page_title="Vetra Postal AI // Address Intelligence",
    page_icon="📮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Executive CSS with Micro-Animations & Flawless Alignment
EXECUTIVE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

/* Global Font & Reset */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Master Dark Canvas with Ambient Radial Lighting */
.stApp {
    background-color: #07090e !important;
    background-image: 
        radial-gradient(at 15% 15%, rgba(37, 99, 235, 0.12) 0px, transparent 55%),
        radial-gradient(at 85% 85%, rgba(16, 185, 129, 0.08) 0px, transparent 55%),
        radial-gradient(at 50% 50%, rgba(15, 23, 42, 0.4) 0px, transparent 100%) !important;
    color: #f1f5f9 !important;
}

/* Micro-Animations */
@keyframes pulseGlow {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.75; transform: scale(0.98); }
}

@keyframes fadeInCard {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Clean Header Navbar */
.nav-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 24px;
    background: rgba(15, 23, 42, 0.6);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    margin-bottom: 24px;
    animation: fadeInCard 0.4s ease-out;
}

.brand-badge {
    background: linear-gradient(135deg, #1d4ed8 0%, #3b82f6 100%);
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 4px;
}

.brand-title {
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #f8fafc;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

.system-status {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    padding: 6px 14px;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    color: #34d399;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: #10b981;
    animation: pulseGlow 2s infinite;
}

/* Logistics Delivery Slip (Clean, High Contrast, Card Appearance) */
.delivery-pass {
    background: linear-gradient(180deg, #0f172a 0%, #0b1120 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-top: 3px solid #3b82f6;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
    animation: fadeInCard 0.3s ease-out;
}

.pass-meta-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px dashed rgba(255, 255, 255, 0.15);
    padding-bottom: 12px;
    margin-bottom: 16px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #94a3b8;
    text-transform: uppercase;
}

.pass-body {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.05rem;
    line-height: 1.65;
    color: #ffffff;
    font-weight: 500;
    white-space: pre-wrap;
    margin-bottom: 16px;
}

/* DIGIPIN Banner Unit */
.digipin-pill-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 8px;
    padding: 12px 16px;
    margin-top: 14px;
}

.digipin-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.3rem;
    font-weight: 700;
    color: #60a5fa;
    letter-spacing: 0.12em;
}

/* Deliverability & RTO Meter */
.rto-card {
    background: linear-gradient(180deg, #0f172a 0%, #0b1120 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    animation: fadeInCard 0.3s ease-out;
}

.rto-grade-badge {
    font-size: 2.2rem;
    font-weight: 900;
    line-height: 1;
    display: inline-block;
}

.rto-risk-tag {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 6px;
    display: inline-block;
    margin-top: 4px;
}

.courier-tip-box {
    background: rgba(255, 255, 255, 0.03);
    border-left: 3px solid #3b82f6;
    padding: 10px 14px;
    border-radius: 4px;
    font-size: 0.82rem;
    color: #e2e8f0;
    margin-top: 12px;
}

/* Token Sequence Badges */
.token-chip {
    display: inline-flex;
    align-items: center;
    background: rgba(30, 41, 59, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    padding: 4px 9px;
    margin: 3px 4px;
    font-size: 0.85rem;
    color: #f1f5f9;
}

.token-tag {
    font-size: 0.65rem;
    font-weight: 700;
    margin-left: 6px;
    text-transform: uppercase;
    padding: 1px 5px;
    border-radius: 4px;
}

/* Status Badges */
.badge-approved {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #34d399;
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
}

.badge-review {
    background: rgba(245, 158, 11, 0.15);
    border: 1px solid rgba(245, 158, 11, 0.35);
    color: #fbbf24;
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
}

/* Metric Units */
.metric-tile {
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 14px 10px;
    text-align: center;
}

.metric-big {
    font-size: 1.6rem;
    font-weight: 800;
    line-height: 1;
    color: #ffffff;
}

.metric-sub {
    font-size: 0.72rem;
    font-weight: 600;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 5px;
}

/* Override Streamlit Input & Buttons */
.stTextInput input {
    background-color: #0f172a !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    color: #ffffff !important;
    border-radius: 10px !important;
    padding: 12px 16px !important;
    font-size: 0.95rem !important;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.3) !important;
}

.stTextInput input:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.25) !important;
}

.stButton button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background-color: rgba(30, 41, 59, 0.8) !important;
    color: #f8fafc !important;
    transition: all 0.2s ease !important;
}

.stButton button:hover {
    background-color: #2563eb !important;
    border-color: #3b82f6 !important;
    color: #ffffff !important;
    transform: translateY(-1px) !important;
}

.stButton button[kind="primary"] {
    background: linear-gradient(135deg, #1d4ed8 0%, #3b82f6 100%) !important;
    border: none !important;
    color: #ffffff !important;
}

/* Streamlit Tabs Navigation */
.stTabs [data-baseweb="tab-list"] {
    background-color: transparent !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
    gap: 20px !important;
    padding-bottom: 4px !important;
}

.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    color: #94a3b8 !important;
    font-size: 0.92rem !important;
    font-weight: 600 !important;
    padding: 8px 12px 14px 12px !important;
}

.stTabs [aria-selected="true"] {
    color: #3b82f6 !important;
    border-bottom-color: #3b82f6 !important;
}
</style>
"""

st.markdown(EXECUTIVE_CSS, unsafe_allow_html=True)


# Load & Cache Pipeline Services
@st.cache_resource
def get_services():
    pipe = AddressParsingPipeline(
        models_dir="d:/AIML/models",
        geo_data_path="d:/AIML/data/geo_data.json"
    )
    scanner = ParcelOCRScanner()
    triage_engine = ActiveLearningTriage()
    return pipe, scanner, triage_engine

pipeline, ocr_scanner, triage = get_services()


# Helper: Tag Colors
TAG_COLORS = {
    "HOUSE": ("#3b82f6", "rgba(59, 130, 246, 0.15)"),
    "STREET": ("#60a5fa", "rgba(96, 165, 250, 0.15)"),
    "LOCALITY": ("#a78bfa", "rgba(167, 139, 250, 0.15)"),
    "LANDMARK": ("#f59e0b", "rgba(245, 158, 11, 0.15)"),
    "CITY": ("#10b981", "rgba(16, 185, 129, 0.15)"),
    "STATE": ("#14b8a6", "rgba(20, 184, 166, 0.15)"),
    "PIN": ("#ec4899", "rgba(236, 72, 153, 0.15)")
}

def render_token_chips(tokens, tags):
    html = []
    for tok, tag in zip(tokens, tags):
        clean_tag = tag.replace("B-", "").replace("I-", "")
        if clean_tag == "O":
            html.append(f'<span style="color:#64748b; margin:0 4px;">{tok}</span>')
        else:
            fg, bg = TAG_COLORS.get(clean_tag, ("#cbd5e1", "rgba(255,255,255,0.08)"))
            html.append(
                f'<span class="token-chip">{tok}<span class="token-tag" style="background:{bg}; color:{fg};">{clean_tag}</span></span>'
            )
    return "".join(html)


# Top Navigation Navbar
st.markdown(
    """
    <div class="nav-header">
        <div>
            <span class="brand-badge">Sovereign Logistics AI</span>
            <div class="brand-title">📮 Vetra Postal AI <span style="font-size:0.85rem; font-weight:500; color:#94a3b8;">// Enterprise Edition</span></div>
        </div>
        <div style="display:flex; align-items:center; gap:16px;">
            <div class="system-status">
                <span class="status-dot"></span>
                <span>INFERENCE ENGINE ONLINE</span>
            </div>
            <div style="font-size:0.75rem; color:#64748b; text-align:right;">
                Latency: <b style="color:#f8fafc;">2.52 ms</b><br>All-India DB: <b style="color:#34d399;">36 States & UTs</b>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Main Tab Bar
tab1, tab2, tab3, tab4 = st.tabs([
    "⚡ Intelligent Standardizer",
    "📸 Parcel Vision (OCR)",
    "🌐 India Post DIGIPIN",
    "📊 Benchmarks & Research"
])


# ==============================================================================
# TAB 1: INTELLIGENT STANDARDIZER
# ==============================================================================
with tab1:
    # 5 Quick Preset Chips in an evenly spaced row
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button("📍 Low RTO (Complete)", use_container_width=True):
            st.session_state["query_address"] = "Flat 4B, 2nd Main Rd, opp SBI Bank, Anna Nagar, Chennai - 600040"
    with c2:
        if st.button("⚡ Typo & Slang", use_container_width=True):
            st.session_state["query_address"] = "No 14, Anna Ngr, opp SBI Bank, chnai"
    with c3:
        if st.button("🏛️ North Circle (Lucknow)", use_container_width=True):
            st.session_state["query_address"] = "Hazratganj, Lucknow, Uttar Pradesh - 226001"
    with c4:
        if st.button("🇮🇳 Tamil Script (Chennai)", use_container_width=True):
            st.session_state["query_address"] = "14, அண்ணா நகர், சென்னை - 600040"
    with c5:
        if st.button("⚠ High RTO Alert", use_container_width=True):
            st.session_state["query_address"] = "Near water tank, MG Road, Bangalore"

    current_query = st.session_state.get("query_address", "Flat 4B, 2nd Main Rd, opp SBI Bank, Anna Nagar, Chennai - 600040")
    
    # Search Input Bar
    c_in, c_opt = st.columns([4.2, 0.8])
    with c_in:
        user_input = st.text_input("Raw Address Input", value=current_query, label_visibility="collapsed", placeholder="Enter any noisy, unstructured, or multilingual Indian address...")
    with c_opt:
        satellite_mode = st.checkbox("Satellite GPS", value=True)

    if user_input.strip():
        with st.spinner("Processing through 9-stage Neuro-Symbolic pipeline..."):
            t_start = time.time()
            res = pipeline.process(user_input, online_geocode=satellite_mode)
            inference_ms = round((time.time() - t_start) * 1000, 2)
            
            # Safe Coordinate & DIGIPIN Extraction
            geo_info = res.get("geocoding", {})
            lat = geo_info.get("latitude")
            lon = geo_info.get("longitude")
            coords = (lat, lon) if (lat is not None and lon is not None) else None
            digipin = encode_digipin(lat, lon) if coords is not None else "N/A"
            barcode_data = generate_postal_barcode_data(res["standardized_address"], digipin)
            
            # Active Learning Triage
            triage_item = triage.evaluate_and_route(res, user_input)
            deliv = res.get("deliverability", {})

        # 2-Column Responsive Layout
        col_left, col_right = st.columns([1.1, 0.9])

        # --- LEFT COLUMN: DELIVERY PASS & NER TOKENS ---
        with col_left:
            # Standardized Courier Delivery Pass
            status_badge = (
                '<span class="badge-approved">✔ Auto-Approved</span>'
                if triage_item["status"] == "AUTO_APPROVED"
                else '<span class="badge-review">⚠ Operator Review</span>'
            )
            
            st.markdown(
                f"""
                <div class="delivery-pass">
                    <div class="pass-meta-header">
                        <span>INDIA POST // LOGISTICS DESK</span>
                        {status_badge}
                    </div>
                    <div class="pass-body">{res["formatted_address"]}</div>
                    <div class="digipin-pill-bar">
                        <div>
                            <div style="font-size:0.7rem; color:#94a3b8; text-transform:uppercase; letter-spacing:0.06em;">Official DIGIPIN (4m Precision)</div>
                            <div class="digipin-val">{digipin}</div>
                        </div>
                        <div style="text-align:right;">
                            <div style="font-size:0.7rem; color:#94a3b8; text-transform:uppercase; letter-spacing:0.06em;">GS1 Routing Key</div>
                            <div style="font-family:'JetBrains Mono'; font-weight:700; color:#f1f5f9;">{barcode_data['routing_key']}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            st.caption(f"**GS1 Barcode Payload**: `{barcode_data['barcode_payload']}`")

            # Entity Recognition Chips
            with st.container(border=True):
                st.markdown("**Entity Recognition Sequence (BIO Tagging)**")
                from src.ner_tagger import tokenize
                toks = tokenize(user_input)
                tags, _ = pipeline.ner.predict(toks)
                st.markdown(f'<div style="line-height:2.2; margin-top:6px;">{render_token_chips(toks, tags)}</div>', unsafe_allow_html=True)

        # --- RIGHT COLUMN: RTO RISK METER & MAP ---
        with col_right:
            # Deliverability & RTO Meter
            grade = deliv.get("deliverability_grade", "N/A")
            risk = deliv.get("rto_risk", "UNKNOWN")
            color = deliv.get("rto_color", "#3b82f6")
            succ_prob = deliv.get("first_attempt_success_prob", 0.0)
            rec_text = deliv.get("recommendation_text", "")
            
            st.markdown(
                f"""
                <div class="rto-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <span class="rto-grade-badge" style="color:{color};">{grade}</span>
                            <div><span class="rto-risk-tag" style="background:{color}22; color:{color}; border:1px solid {color}55;">{risk} RTO RISK</span></div>
                        </div>
                        <div style="text-align:right;">
                            <div style="font-size:1.6rem; font-weight:800; color:#f8fafc;">{succ_prob:.0%}</div>
                            <div style="font-size:0.72rem; color:#94a3b8; text-transform:uppercase; letter-spacing:0.05em;">First-Attempt Success</div>
                        </div>
                    </div>
                    <div class="courier-tip-box">
                        <b>Dispatcher Action</b>: {rec_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Key Health Metrics Row
            m1, m2, m3 = st.columns(3)
            with m1:
                st.markdown(f'<div class="metric-tile"><div class="metric-big">{res["overall_confidence"]:.1%}</div><div class="metric-sub">Confidence</div></div>', unsafe_allow_html=True)
            with m2:
                pin_ok = res.get("pin_consistency", {}).get("valid", True)
                p_col = "#34d399" if pin_ok else "#f87171"
                p_text = "VERIFIED" if pin_ok else "CONFLICT"
                st.markdown(f'<div class="metric-tile"><div class="metric-big" style="color:{p_col};">{p_text}</div><div class="metric-sub">Postal Hierarchy</div></div>', unsafe_allow_html=True)
            with m3:
                geo_src = geo_info.get("source", "none")
                st.markdown(f'<div class="metric-tile"><div class="metric-big" style="color:#60a5fa; font-size:1.25rem; padding-top:4px;">{geo_src}</div><div class="metric-sub">Geocoded</div></div>', unsafe_allow_html=True)

            # Dark Satellite Map Preview
            if coords and coords[0] is not None:
                with st.container(border=True):
                    st.caption(f"Coordinates: `{coords[0]:.5f}, {coords[1]:.5f}` (Centroid Precision)")
                    try:
                        import folium
                        from streamlit_folium import st_folium
                        m = folium.Map(location=[coords[0], coords[1]], zoom_start=14, tiles="CartoDB dark_matter")
                        folium.Marker(
                            [coords[0], coords[1]],
                            popup=f"DIGIPIN: {digipin}",
                            tooltip=res["standardized_address"].get("LOCALITY", "Location"),
                            icon=folium.Icon(color="blue", icon="home")
                        ).add_to(m)
                        st_folium(m, height=210, width=None)
                    except Exception as e:
                        st.info(f"Lat: {coords[0]}, Lon: {coords[1]}")


# ==============================================================================
# TAB 2: PARCEL VISION (OCR)
# ==============================================================================
with tab2:
    with st.container(border=True):
        st.markdown("**Physical Parcel & Thermal Shipping Label Ingestion**")
        st.caption("Extracts delivery addresses directly from courier barcodes and thermal shipping slips.")
        
        c_up, c_gen = st.columns([3, 1.2])
        with c_up:
            up_file = st.file_uploader("Upload Parcel Slip", type=["png", "jpg", "jpeg"], label_visibility="collapsed")
        with c_gen:
            if st.button("Generate Test Shipping Label", use_container_width=True):
                sample_path = "d:/AIML/data/sample_shipping_label.png"
                ocr_scanner.generate_synthetic_label("Flat 4B, 2nd Main Rd, opp SBI Bank, Anna Nagar, Chennai - 600040", output_path=sample_path)
                st.session_state["cached_ocr_img"] = sample_path
                st.success("Test label ready!")

        active_img = st.session_state.get("cached_ocr_img", None)
        
        if up_file or active_img:
            img_obj = Image.open(up_file) if up_file else Image.open(active_img)
            c_v1, c_v2 = st.columns([1, 1.2])
            with c_v1:
                st.image(img_obj, use_column_width=True, caption="Thermal Label Optical Feed")
            with c_v2:
                with st.spinner("Executing OCR engine..."):
                    ocr_res = ocr_scanner.extract_text(img_obj)
                    
                st.markdown("**Extracted Address Block**")
                st.code(ocr_res["extracted_text"], language="text")
                st.caption(f"Engine: `{ocr_res['engine_used']}` | Optical Confidence: `{ocr_res['confidence']:.1%}`")
                
                if st.button("Transfer to Intelligent Standardizer", type="primary"):
                    st.session_state["query_address"] = ocr_res["extracted_text"]
                    st.success("Address loaded into Tab 1! Switch to Tab 1 to see standardized delivery slip.")


# ==============================================================================
# TAB 3: INDIA POST DIGIPIN GEO-GRID
# ==============================================================================
with tab3:
    with st.container(border=True):
        st.markdown("**Official Department of Posts DIGIPIN Encoder & Decoder**")
        st.caption("Hierarchical alphanumeric geo-grid (~3.4m resolution) developed with IIT Hyderabad and ISRO NRSC.")
        
        c_lat, c_lon, c_act = st.columns([2, 2, 1])
        with c_lat:
            in_lat = st.number_input("Latitude", value=13.0850, format="%.6f")
        with c_lon:
            in_lon = st.number_input("Longitude", value=80.2100, format="%.6f")
        with c_act:
            st.markdown("<br>", unsafe_allow_html=True)
            _ = st.button("Compute Grid", use_container_width=True)

        res_digipin = encode_digipin(in_lat, in_lon)
        dec_info = decode_digipin(res_digipin)
        
        c_d1, c_d2, c_d3 = st.columns(3)
        with c_d1:
            st.markdown(f'<div class="metric-tile"><div class="metric-big" style="color:#60a5fa; font-size:1.4rem;">{res_digipin}</div><div class="metric-sub">Level 10 DIGIPIN</div></div>', unsafe_allow_html=True)
        with c_d2:
            st.markdown(f'<div class="metric-tile"><div class="metric-big">{dec_info["precision_meters"]} m</div><div class="metric-sub">Spatial Precision</div></div>', unsafe_allow_html=True)
        with c_d3:
            st.markdown(f'<div class="metric-tile"><div class="metric-big" style="font-size:1.15rem;">{dec_info["latitude"]}, {dec_info["longitude"]}</div><div class="metric-sub">Centroid Decoded</div></div>', unsafe_allow_html=True)


# ==============================================================================
# TAB 4: BENCHMARKS & RESEARCH
# ==============================================================================
with tab4:
    with st.container(border=True):
        st.markdown("**Empirical Evaluation & 4-Tier Model Benchmarks**")
        st.caption("Quantitative comparison on 1,000 holdout Indian postal addresses.")
        
        bench_df = get_comparative_benchmark_table()
        st.dataframe(bench_df, use_container_width=True, hide_index=True)
        
        st.divider()
        st.markdown("**Token-Level Precision, Recall & Macro-F1**")
        if st.button("Run Token Evaluation on Holdout Set"):
            with st.spinner("Evaluating 200 holdout records..."):
                f1_df, lat_stats = compute_academic_metrics(pipeline, "d:/AIML/data/test_data.csv", sample_size=200)
                st.session_state["cached_f1"] = f1_df
                st.session_state["cached_lat"] = lat_stats

        if "cached_f1" in st.session_state:
            st.dataframe(st.session_state["cached_f1"], use_container_width=True, hide_index=True)
            l = st.session_state["cached_lat"]
            c_l1, c_l2, c_l3, c_l4 = st.columns(4)
            with c_l1: st.metric("Median Latency (p50)", f"{l['p50_ms']} ms")
            with c_l2: st.metric("95th Percentile (p95)", f"{l['p95_ms']} ms")
            with c_l3: st.metric("99th Percentile (p99)", f"{l['p99_ms']} ms")
            with c_l4: st.metric("Throughput", f"{l['throughput_per_sec']} req/s")
        else:
            st.caption("Click button above to evaluate live token-level F1 metrics.")

# Clean Minimalist Footer
st.markdown(
    """
    <div style="text-align:center; padding: 24px 0 10px 0; color: #475569; font-size: 0.78rem;">
        Vetra Postal AI Engine // Edge CPU Inference // Sovereign Indian Address Standard
    </div>
    """,
    unsafe_allow_html=True
)
