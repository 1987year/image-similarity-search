# 图片相似度检索系统

基于 **CLIP + ChromaDB** 的本地图片相似度检索工具。上传一张图片，自动检索图库中最相似的结果。

## 功能

- **以图搜图** — 上传图片，按相似度从高到低返回结果
- **批量导入** — 扫描指定目录，自动提取特征并建索引
- **相似度阈值** — 可调节最低匹配分数，杜绝无关图片误判
- **数据持久化** — 向量存入 ChromaDB，重启程序数据不丢失
- **本地运行** — 数据不出本机

## 技术栈

| 组件 | 选型 |
|------|------|
| 特征提取 | OpenCLIP (ViT-B/32) |
| 向量检索 | ChromaDB (HNSW + 余弦距离) |
| Web UI | Streamlit |
| 向量维度 | 512（L2 归一化，余弦相似度） |

## 快速开始

### 环境要求

- Python 3.10+
- 首次运行需下载 CLIP 模型（约 350MB）

### 安装与运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

或者双击 `start.bat` 一键启动。

浏览器打开 `http://localhost:8501`。

## 使用

1. 启动后在左侧 **操作面板** 查看图库状态
2. 在 **批量导入** 中输入图片文件夹路径，点击扫描并导入
3. 在 **图片检索** 中上传查询图片，调整返回数量和最低相似度
4. 点击开始检索，结果在右侧以网格展示，按相似度从高到低排列

## 项目结构

```
image-similarity-search/
├── app.py               # Streamlit 入口 + UI
├── config.py            # 全局配置
├── engine/
│   ├── embedder.py      # CLIP 特征提取（L2 归一化）
│   └── milvus_store.py  # ChromaDB 向量存储封装
└── requirements.txt     # 依赖
```

## 数据

- `milvus_data/` — ChromaDB 持久化数据目录（重启不丢失）
- `models/` — 下载的 CLIP 模型缓存
- `data/` — 用户图片存储
