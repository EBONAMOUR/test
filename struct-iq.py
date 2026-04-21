import streamlit as st
import pandas as pd
import json
import re
import io
from snowflake.snowpark.context import get_active_session
from datetime import datetime

st.set_page_config(page_title="StructIQ", page_icon="📄", layout="wide", initial_sidebar_state="expanded")
session = get_active_session()

# Ensure we use ACCOUNTADMIN role for full access
try:
    session.sql("USE ROLE ACCOUNTADMIN").collect()
except:
    pass  # May already be using correct role or not have permission to switch

# =============================================================================
# GLOBAL STYLES
# =============================================================================

def inject_global_styles():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html,body,[class*="css"]{font-family:'Inter',sans-serif!important;background-color:#FFFFFF!important;color:#1E293B!important}
    #MainMenu{visibility:hidden}footer{visibility:hidden}
    .main,.block-container{background-color:#FFFFFF!important}
    .stApp{background-color:#FFFFFF!important}
    .block-container{padding-top:1rem;max-width:1280px}
    .stButton>button{border-radius:8px!important;font-family:'Inter',sans-serif!important;font-weight:500!important}
    .stButton>button[kind="primary"]{background-color:#1570EF!important;color:#FFF!important;border:none!important}
    .stButton>button[kind="secondary"]{background-color:#EEF1F5!important;color:#2D3A4A!important;border:none!important}
    section[data-testid="stSidebar"]{background-color:#FFFFFF!important;border-right:1px solid #E2E8F0}
    section[data-testid="stSidebar"]>div{padding-top:0;background-color:#FFFFFF!important}
    section[data-testid="stSidebar"] .stButton>button{text-align:left!important;justify-content:flex-start!important}
    .glass-card{background:#FFFFFF;border:1px solid #DDE3EB;border-radius:8px;padding:20px;box-shadow:0 1px 2px rgba(0,0,0,0.05);margin-bottom:12px}
    .section-header{font-size:20px;font-weight:600;color:#1E293B;margin:24px 0 16px 0;padding-bottom:8px;border-bottom:2px solid #1570EF}
    .page-title{font-size:24px;font-weight:600;color:#1E293B;margin-bottom:4px}
    .page-subtitle{font-size:14px;color:#6B7A8D;margin-bottom:24px}
    .stTabs [data-baseweb="tab-list"]{gap:8px}
    .stTabs [data-baseweb="tab"]{background-color:#F5F7FA;border-radius:8px 8px 0 0;padding:10px 20px;font-weight:500}
    .stTabs [aria-selected="true"]{background-color:#1570EF!important;color:#FFFFFF!important}
    [data-testid="stDataFrame"]{background-color:#FFFFFF!important}
    [data-testid="stDataFrame"] > div{background-color:#FFFFFF!important}
    .stDataFrame{background-color:#FFFFFF!important}
    [data-testid="stFileUploader"]{background-color:#FFFFFF!important}
    [data-testid="stFileUploader"] section{background-color:#FAFBFC!important;border:2px dashed #E2E8F0!important;border-radius:12px!important}
    [data-testid="stTextInput"] input{background-color:#FFFFFF!important;color:#1E293B!important;border:1px solid #E2E8F0!important;border-radius:8px!important}
    [data-testid="stSelectbox"] > div{background-color:#FFFFFF!important}
    /* Force light mode on all dropdowns, popovers, and menus */
    [data-baseweb="popover"]{background-color:#FFFFFF!important}
    [data-baseweb="popover"] > div{background-color:#FFFFFF!important}
    [data-baseweb="menu"]{background-color:#FFFFFF!important}
    [data-baseweb="menu"] li{background-color:#FFFFFF!important;color:#1E293B!important}
    [data-baseweb="menu"] li:hover{background-color:#F5F7FA!important}
    [data-baseweb="select"] > div{background-color:#FFFFFF!important;color:#1E293B!important}
    [data-baseweb="select"] span{color:#1E293B!important}
    [role="listbox"]{background-color:#FFFFFF!important}
    [role="listbox"] li{background-color:#FFFFFF!important;color:#1E293B!important}
    [role="listbox"] li:hover{background-color:#F5F7FA!important}
    [role="option"]{background-color:#FFFFFF!important;color:#1E293B!important}
    [role="option"]:hover{background-color:#F5F7FA!important}
    /* Multiselect and other inputs */
    [data-testid="stMultiSelect"] > div{background-color:#FFFFFF!important}
    [data-baseweb="tag"]{background-color:#EEF1F5!important;color:#1E293B!important}
    /* Table styling */
    table{background-color:#FFFFFF!important;color:#1E293B!important}
    th,td{background-color:#FFFFFF!important;color:#1E293B!important}
    thead tr{background-color:#F8FAFC!important}
    </style>""", unsafe_allow_html=True)

def main():
    inject_global_styles()
    
    # Custom sidebar styles
    st.markdown("""
    <style>
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E5E9F0 !important;
    }
    section[data-testid="stSidebar"] > div {
        padding-top: 0 !important;
    }
    
    /* Hide default sidebar buttons styling */
    section[data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        border: none !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 12px 16px !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        color: #4A5568 !important;
        border-radius: 8px !important;
        margin: 2px 8px !important;
        width: calc(100% - 16px) !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: #F0F4FF !important;
        color: #3B82F6 !important;
    }
    
    /* Navigation item styling */
    .nav-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 16px;
        margin: 2px 8px;
        border-radius: 8px;
        cursor: pointer;
        font-size: 15px;
        font-weight: 500;
        color: #4A5568;
        transition: all 0.15s ease;
        text-decoration: none;
    }
    .nav-item:hover {
        background: #F0F4FF;
        color: #3B82F6;
    }
    .nav-item.active {
        background: #EEF2FF;
        color: #3B82F6;
    }
    .nav-item svg {
        width: 20px;
        height: 20px;
        flex-shrink: 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        # Logo and title
        st.markdown("""
<table style="padding: 20px 16px 24px 16px; border-collapse: collapse;"><tr>
<td style="width: 40px; vertical-align: middle;">
<div style="width: 40px; height: 40px; background: #3B82F6; border-radius: 10px; text-align: center; line-height: 40px;">
<span style="color: white; font-size: 20px; font-weight: 700;">S</span>
</div>
</td>
<td style="vertical-align: middle; padding-left: 12px;">
<span style="font-size: 20px; font-weight: 700; color: #1E293B;">StructIQ</span>
</td>
</tr></table>
        """, unsafe_allow_html=True)
        
        st.markdown("<div style='height: 1px; background: #E5E9F0; margin: 0 16px 12px 16px;'></div>", unsafe_allow_html=True)
        
        # Navigation with SVG icons
        nav_items = [
            ("Home", "home", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>'),
            ("Dashboard", "dashboard", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>'),
            ("Document Upload", "documents", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>'),
            ("Data Sources", "sources", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>'),
            ("Templates", "templates", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline></svg>'),
            ("Copilot", "copilot", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>'),
            ("Benchmarks", "analytics", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>'),
            ("Audit Log", "audit", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>'),
            ("Resources", "resources", '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>')
        ]
        
        if "current_page" not in st.session_state:
            st.session_state.current_page = "home"
        
        for label, page_key, icon_svg in nav_items:
            is_active = st.session_state.current_page == page_key
            bg_color = "#EEF2FF" if is_active else "transparent"
            text_color = "#3B82F6" if is_active else "#64748B"
            font_weight = "600" if is_active else "500"
            
            col1, col2 = st.columns([1, 11])
            with col1:
                st.markdown(f"""
                <div style="color: {text_color}; padding-top: 8px;">
                    {icon_svg}
                </div>
                """, unsafe_allow_html=True)
            with col2:
                if st.button(label, key=f"nav_{page_key}", use_container_width=True):
                    st.session_state.current_page = page_key
                    st.rerun()
    
    # Main content area
    page = st.session_state.current_page
    
    if page == "home":
        render_home()
    elif page == "dashboard":
        render_dashboard()
    elif page == "documents":
        render_documents()
    elif page == "sources":
        render_sources()
    elif page == "templates":
        render_templates()
    elif page == "copilot":
        render_copilot()
    elif page == "analytics":
        render_analytics()
    elif page == "audit":
        render_analytics()  # Reuse analytics for audit log
    elif page == "resources":
        render_resources()
    else:
        render_home()

if __name__ == "__main__":
    main()
