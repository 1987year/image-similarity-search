# 图片相似度检索系统

基于 **CLIP + Milvus Lite** 的本地图片相似度检索工具。上传一张图片，自动检索图库中最相似的结果。

## 功能

- **以图搜图** — 上传图片，按相似度从高到低返回结果
- **批量导入** — 扫描指定目录，自动提取特征并建索引
- **相似度阈值** — 可调节最低匹配分数，杜绝无关图片误判
- **数据持久化** — 向量存入 Milvus Lite，重启程序数据不丢失
- **本地运行** — 数据不出本机，无需联网（首次需下载模型除外）

## 技术栈

| 组件 | 选型 |
|------|------|
| 特征提取 | OpenCLIP (ViT-B/32) |
| 向量检索 | Milvus Lite (IVF_FLAT + 内积) |
| Web UI | Streamlit |
| 向量维度 | 512（L2 归一化 → 余弦相似度） |

## 部署

### 系统要求

- Windows 10/11
- Python 3.8 ~ 3.12（Milvus Lite 暂不支持 Python 3.13）

### 安装

```bash
pip install -r requirements.txt
```

### 启动

**方式一：** 双击 `start.bat`（会自动检查 Python 版本）

**方式二：** 命令行执行
```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。

首次运行会自动下载 CLIP 模型（约 350MB），请耐心等待。

## 使用

1. 启动后在左侧 **操作面板** 查看图库状态
2. 在 **批量导入** 中输入图片文件夹路径，点击扫描并导入
3. 在 **图片检索** 中上传查询图片，调整返回数量和最低相似度（0~1）
4. 点击开始检索，结果在右侧以网格展示，按相似度从高到低排列

## 项目结构

```
image-similarity-search/
├── app.py               # Streamlit 入口 + UI
├── config.py            # 全局配置
├── start.bat            # 一键启动脚本
├── requirements.txt     # 依赖
└── engine/
    ├── embedder.py      # CLIP 特征提取（L2 归一化）
    └── milvus_store.py  # Milvus Lite 向量存储
```

## 数据

- `milvus_data/` — Milvus Lite 持久化数据（重启不丢失）
- `models/` — CLIP 模型缓存
- `data/` — 用户图片目录
