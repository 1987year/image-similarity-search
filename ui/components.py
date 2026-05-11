"""
可复用 UI 组件 — 画廊、状态卡片、进度条等。
"""
import streamlit as st
from PIL import Image


def render_gallery(results: list[dict], columns: int = 3):
    """以 N 列网格展示检索结果，每张图片标注相似度百分比。"""
    if not results:
        st.info("暂无符合阈值的结果")
        return
    cols = st.columns(columns)
    for i, item in enumerate(results):
        col = cols[i % columns]
        with col:
            try:
                img = Image.open(item["image_path"])
                score_pct = item.get("score", 0) * 100
                col.image(img, use_container_width=True)
                # 根据相似度分颜色标注
                if score_pct >= 90:
                    color = "#2e7d32"
                    badge = "高"
                elif score_pct >= 75:
                    color = "#f57c00"
                    badge = "中"
                else:
                    color = "#757575"
                    badge = "低"
                col.markdown(
                    f'<p style="text-align:center; margin:4px 0; font-weight:700; '
                    f'color:{color};">相似度 {score_pct:.1f}% [{badge}]</p>',
                    unsafe_allow_html=True,
                )
                with col.expander("详情"):
                    st.caption(f"文件名: {item.get('filename', '-')}")
                    st.caption(f"尺寸: {item.get('width', 0)}x{item.get('height', 0)}")
            except Exception:
                col.warning(f"图片无法加载: {item.get('filename', '未知')}")


def render_stats_card(count: int, is_ready: bool):
    """数据库状态卡片。"""
    cols = st.columns(3)
    cols[0].metric("已索引图片", count)
    cols[1].metric("数据库状态", "就绪" if is_ready else "未初始化")
    cols[2].metric("向量维度", "512")


def render_query_image(image, caption: str = "查询图片"):
    """在侧边栏展示查询图片（接受 PIL Image 对象）。"""
    try:
        st.image(image, caption=caption, use_container_width=True)
    except Exception:
        st.warning("无法预览")
