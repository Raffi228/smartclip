# SmartClip (智剪) - 智能视频切片工具

SmartClip 是一款基于 AI 的智能视频剪辑工具，能够自动分析长视频字幕，提取出最具传播价值的精彩片段（Highlight），并生成适合小红书等社交媒体的标题和文案。

## 🚀 核心功能

*   **智能识别**: 集成火山引擎 Doubao API，精准识别视频中的高光时刻（如即兴演讲、感人故事、精彩点评）。
*   **自动切片**: 基于 FFmpeg 的高精度视频切割，自动剔除无聊的会议过场和废话。
*   **字幕烧录**: 自动将字幕烧录进视频底部，支持长句智能拆分，确保阅读体验。
*   **爆款文案**: 自动生成小红书风格的标题（带 Emoji）和吸引人的摘要。

## 🛠 使用流程

1.  **上传文件**: 在网页端上传视频文件（.mp4）和对应的字幕文件（.txt）。
2.  **AI 分析**: 系统会自动解析字幕，调用 AI 模型分析内容，筛选出 5-10 个最佳片段。
3.  **视频处理**:
    *   系统根据时间戳切割视频。
    *   自动生成 SRT 字幕并烧录到视频中。
4.  **结果展示**: 网页端展示所有生成的切片，支持在线预览和一键下载。

## 🏗 技术架构

本项目采用前后端分离架构：

### 前端 (Frontend)
*   **框架**: React + Vite
*   **UI**: 自定义深色科技风主题
*   **交互**: 实时上传进度反馈，视频预览播放器。

### 后端 (Backend)
*   **核心**: FastAPI (Python)
*   **AI 引擎**: Volcengine Doubao (`doubao-seed-1-6-251015`)
*   **视频处理**: FFmpeg (视频切割 + 字幕滤镜)
*   **核心逻辑**:
    *   `processor.py`: 包含字幕解析、AI Prompt 优化、字幕拆分算法及 FFmpeg 调用封装。

## � 快速开始

### 环境要求
*   Python 3.8+
*   Node.js & npm
*   FFmpeg (需配置到系统环境变量)

### 启动后端
```bash
cd smartclip/backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

### 启动前端
```bash
cd smartclip/frontend
npm install
npm run dev
```

访问 `http://localhost:5173` 即可使用。
