"""
Streamlit 入口 — 图片相似度检索系统。
启动方式: streamlit run app.py
"""
import sys
import os

# 确保项目根目录在 sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from ui.pages import get_engine, run_sidebar, run_main

st.set_page_config(
    page_title="图片相似度检索系统",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    engine = get_engine()
    run_sidebar(engine)
    run_main(engine)


if __name__ == "__main__":
    main()
