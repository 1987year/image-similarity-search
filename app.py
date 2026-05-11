"""
图片相似度检索系统 — Streamlit 主入口。
CLIP 提取特征 → Milvus Lite 向量检索。
"""
import os
import streamlit as st
from PIL import Image
from engine.embedder import ClipEmbedder
from engine.milvus_store import MilvusStore
from config import SUPPORTED_EXTENSIONS, DEFAULT_TOP_K, MAX_TOP_K, BATCH_SIZE

st.set_page_config(page_title="图片相似度检索系统", layout="wide")


# ===== 单例初始化（跨 Session 复用） =====

@st.cache_resource
def get_embedder():
    return ClipEmbedder()


@st.cache_resource
def get_store():
    return MilvusStore()


# ===== 工具函数 =====

def scan_images(dir_path: str) -> list[str]:
    files = []
    for fname in sorted(os.listdir(dir_path)):
        if fname.lower().endswith(SUPPORTED_EXTENSIONS):
            files.append(os.path.join(dir_path, fname))
    return files


# ===== 主界面 =====

def main():
    embedder = get_embedder()
    store = get_store()

    # ---- 侧边栏 ----
    with st.sidebar:
        st.header("操作面板")
        st.caption(f"**图库状态：** {store.count} 张图片")

        st.divider()

        # 检索区
        st.subheader("图片检索")
        uploaded = st.file_uploader(
            "上传查询图片",
            type=["jpg", "jpeg", "png", "bmp", "webp"],
            key="query_uploader",
        )
        top_k = st.slider("返回数量", 1, MAX_TOP_K, DEFAULT_TOP_K)
        min_score = st.slider(
            "最低相似度", 0.0, 1.0, 0.5, 0.05,
            help="低于此阈值的结果将被过滤",
        )

        if uploaded is not None:
            query_img = Image.open(uploaded).convert("RGB")
            st.session_state.query_image = query_img
            st.image(query_img, caption="查询图片", width=200)

            if st.button("开始检索", type="primary", use_container_width=True):
                with st.spinner("正在检索相似图片..."):
                    vec = embedder.embed_image(query_img)
                    results = store.search(vec, top_k=top_k, min_score=min_score)
                    st.session_state.results = results

        st.divider()

        # 批量导入
        st.subheader("批量导入")
        import_dir = st.text_input("图片文件夹路径", placeholder=r"如 D:\照片")
        if import_dir and st.button("扫描并导入", use_container_width=True):
            if not os.path.isdir(import_dir):
                st.error("路径不存在，请重新输入")
            else:
                files = scan_images(import_dir)
                if not files:
                    st.warning("该目录下未找到图片文件")
                else:
                    total = len(files)
                    st.info(f"发现 {total} 张图片")
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    imported = 0

                    for i in range(0, total, BATCH_SIZE):
                        batch_paths = files[i:i + BATCH_SIZE]
                        images, metadatas = [], []
                        for path in batch_paths:
                            try:
                                img = Image.open(path).convert("RGB")
                                images.append(img)
                                metadatas.append({
                                    "image_path": path,
                                    "filename": os.path.basename(path),
                                    "width": img.width,
                                    "height": img.height,
                                    "file_size": os.path.getsize(path),
                                })
                            except Exception:
                                continue

                        if images:
                            vectors = embedder.embed_images(images)
                            store.insert(vectors, metadatas)
                            imported += len(images)

                        done = min(i + BATCH_SIZE, total)
                        progress_bar.progress(done / total)
                        status_text.text(f"导入中 {done}/{total}")

                    progress_bar.progress(1.0)
                    status_text.text(f"导入完成，成功 {imported} 张")
                    st.rerun()

        st.divider()

        # 清空库
        if st.button("清空向量库", use_container_width=True):
            store.drop()
            st.session_state.pop("results", None)
            st.session_state.pop("query_image", None)
            st.rerun()

    # ---- 主区域 ----
    st.title("图片相似度检索系统")
    st.caption("基于 CLIP + Milvus Lite — 本地运行，数据安全")

    results = st.session_state.get("results")
    if results is None:
        st.info("请在左侧上传图片并点击「开始检索」")
    elif len(results) == 0:
        st.warning("未找到相似图片，请先批量导入样本库")
    else:
        st.subheader(f"检索结果（共 {len(results)} 条）")
        cols = st.columns(4)
        for i, r in enumerate(results):
            with cols[i % 4]:
                if os.path.exists(r["image_path"]):
                    st.image(r["image_path"], use_container_width=True)
                else:
                    st.caption("图片文件已移动或删除")
                st.caption(f"**{r['filename']}**")
                st.caption(f"相似度: {r['score']:.2%}")


if __name__ == "__main__":
    main()
