# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import copy_metadata


a = Analysis(
    ['D:\\28051\\Documents\\.claude\\image-similarity-search\\run_app.py'],
    pathex=[],
    binaries=[],
    datas=[('D:\\28051\\Documents\\.claude\\image-similarity-search\\app.py', '.'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\config.py', '.'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\engine', 'engine'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\ui', 'ui'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\utils', 'utils'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\data', 'data'), ('D:\\28051\\Documents\\.claude\\image-similarity-search\\models', 'models'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\static', 'streamlit/static'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\runtime', 'streamlit/runtime'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\components', 'streamlit/components'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\elements', 'streamlit/elements'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\proto', 'streamlit/proto'), ('C:\\Users\\28051\\AppData\\Local\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\local-packages\\Python313\\site-packages\\streamlit\\web', 'streamlit/web')] + copy_metadata('streamlit'),
    hiddenimports=['streamlit', 'streamlit.web.bootstrap', 'faiss', 'faiss.swigfaiss', 'open_clip', 'open_clip_torch', 'transformers', 'torch', 'PIL', 'numpy', 'streamlit.web', 'streamlit.runtime', 'streamlit.commands', 'streamlit.elements', 'streamlit.proto', 'streamlit.vendor', 'streamlit.watcher', 'streamlit.config', 'streamlit.env', 'streamlit.logger'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ImageSimilaritySearch',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ImageSimilaritySearch',
)
