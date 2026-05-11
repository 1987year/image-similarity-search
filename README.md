# 图片相似度检索系统

基于 **CLIP + FAISS** 的本地图片相似度检索工具。上传一张图片，自动检索图库中最相似的结果。

## 功能

- **以图搜图** — 上传图片，按相似度排序返回结果
- **批量导入** — 扫描指定目录，自动提取特征并建索引
- **相似度阈值** — 可调节最低匹配分数（0~1）
- **本地运行** — 数据不出本机，无需联网（首次除外）

## 技术栈

| 组件 | 选型 |
|------|------|
| 特征提取 | OpenCLIP (ViT-B/32) |
| 向量检索 | FAISS (IndexFlatIP + 余弦相似度) |
| Web UI | Streamlit |
| 元数据存储 | SQLite |

## 快速开始

### 方式一：直接运行（需 Python 3.10+）

```bash
pip install -r requirements.txt
streamlit run app.py
```

### 方式二：运行打包版

下载 Release 中的 `ImageSimilaritySearch.exe`，双击启动即可。首次运行需下载 CLIP 模型（约 350MB）。

浏览器会自动打开 `http://127.0.0.1:8501`。

## 使用

1. 启动后在左侧 **操作面板** 查看数据库状态
2. 在 **批量导入** 中输入图片目录路径，点击扫描并导入
3. 在 **图片检索** 中上传查询图片，调整返回数量和最低相似度
4. 点击开始检索，结果在右侧展示

## 项目结构

```
image-similarity-search/
├── app.py                  # Streamlit 入口
├── run_app.py              # 启动器（支持 PyInstaller 打包）
├── config.py               # 全局配置
├── engine/
│   ├── clip_embedder.py    # CLIP 特征提取
│   ├── milvus_store.py     # FAISS + SQLite 存储
│   └── search.py           # 检索编排
├── ui/
│   ├── pages.py            # 页面布局
│   └── components.py       # UI 组件
└── utils/
    ├── image_io.py         # 图片校验
    └── file_scanner.py     # 文件扫描
```

## 打包

```bash
pip install pyinstaller
pyinstaller ImageSimilaritySearch.spec
```

## 许可

MIT
