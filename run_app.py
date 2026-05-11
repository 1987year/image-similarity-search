"""
启动器 — 用于 PyInstaller 打包后的 EXE。
in-process 启动 Streamlit，避免 PyInstaller 下 sys.executable 不可用的问题。
"""
import os
import sys
import threading
import time
import webbrowser


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(root, "app.py")
    port = 8501

    print("正在启动服务...")
    print("首次运行需加载 CLIP 模型，请稍候...")
    print("浏览器将自动打开，请不要关闭此窗口。")

    # 单独线程延迟打开浏览器，不阻塞服务启动
    def _open_browser():
        time.sleep(5)
        webbrowser.open(f"http://127.0.0.1:{port}")

    threading.Thread(target=_open_browser, daemon=True).start()

    # in-process 启动 Streamlit（兼容 PyInstaller 打包环境）
    from streamlit.web import bootstrap

    flag_options = {
        "server.port": port,
        "server.address": "127.0.0.1",
        "server.headless": True,
        "browser.serverAddress": "127.0.0.1",
        "browser.gatherUsageStats": False,
        "logger.level": "error",
    }
    bootstrap.run(app_path, "", [], flag_options)


if __name__ == "__main__":
    main()
