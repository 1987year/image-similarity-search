"""
Streamlit 页面布局 — 侧边栏操作区 + 主区域结果展示。
"""
import os
import streamlit as st
from PIL import Image

from engine.search import ImageSearchEngine
from ui.components import render_gallery, render_stats_card, render_query_image
from utils.image_io import validate_image
from utils.file_scanner import scan_images_with_stats
from config import DEFAULT_TOP_K, MAX_TOP_K


@st.cache_resource
def get_engine() -> ImageSearchEngine:
    """单例引擎，跨 session 复用。"""
    return ImageSearchEngine()


def run_sidebar(engine: ImageSearchEngine):
    """侧边栏：上传查询、批导入、重置。"""
    with st.sidebar:
        st.header("操作面板")

        # ---- 统计 ----
        st.subheader("数据库状态")
        render_stats_card(engine.image_count, engine.store.is_ready)

        st.divider()

        # ---- 查询区 ----
        st.subheader("图片检索")
        uploaded = st.file_uploader(
            "上传查询图片",
            type=["jpg", "jpeg", "png", "bmp", "webp", "gif"],
            key="query_uploader",
        )
        top_k = st.slider("返回数量", 1, MAX_TOP_K, DEFAULT_TOP_K)
        min_score = st.slider(
            "最低相似度阈值", 0.0, 1.0, 0.6, 0.05,
            help="低于此阈值的结果不显示（0.6 = 60%）",
        )

        if uploaded is not None:
            valid, err = validate_image(uploaded)
            if not valid:
                st.error(err)
            else:
                # 直接从上传字节流读取 PIL Image
                query_image = Image.open(uploaded).convert("RGB")
                st.session_state["query_image"] = query_image
                # 预览独立处理，失败不阻塞后续检索
                try:
                    render_query_image(query_image)
                except Exception:
                    st.info("图片上传成功，可直接点击开始检索")

                if st.button("开始检索", type="primary", use_container_width=True):
                    img = st.session_state["query_image"]
                    with st.spinner("正在搜索..."):
                        st.session_state["results"] = engine.search_by_image(
                            img, top_k=top_k, min_score=min_score
                        )

        st.divider()

        # ---- 批量导入 ----
        st.subheader("批量导入")
        import_dir = st.text_input("图片目录路径", placeholder="如 D:\\photos")
        if st.button("扫描并导入", use_container_width=True):
            if not import_dir or not os.path.isdir(import_dir):
                st.error("请输入有效的目录路径")
            else:
                with st.spinner("正在扫描目录..."):
                    scan = scan_images_with_stats(import_dir)
                if scan["total"] == 0:
                    st.warning("目录中未发现支持的图片文件")
                else:
                    st.info(f"扫描到 {scan['total']} 张图片")
                    progress = st.progress(0)
                    status_text = st.empty()

                    def on_progress(done, total):
                        progress.progress(done / total)
                        status_text.text(f"正在导入... {done}/{total}")

                    imported = engine.import_images(scan["files"], on_progress)
                    status_text.text(f"导入完成")
                    progress.progress(1.0)
                    st.success(f"成功导入 {imported} 张图片")
                    st.rerun()

        st.divider()

        # ---- 重置 ----
        st.subheader("系统管理")
        if st.button("重置数据库", type="secondary", use_container_width=True):
            st.warning("此操作将删除所有已索引数据，不可恢复！")
            if st.button("确认重置", type="primary"):
                engine.reset_database()
                st.session_state.pop("results", None)
                st.session_state.pop("query_image", None)
                st.success("数据库已重置")
                st.rerun()


def run_main(engine: ImageSearchEngine):
    """主区域：查询结果展示。"""
    st.title("图片相似度检索系统")
    st.caption("基于 CLIP + FAISS — 本地运行，数据安全")

    results = st.session_state.get("results", None)
    if results is None:
        st.info("请在左侧上传图片并点击「开始检索」")
    elif len(results) == 0:
        st.warning("未找到相似图片，请先导入图片库")
    else:
        st.subheader(f"检索结果（共 {len(results)} 条）")
        render_gallery(results, columns=4)
