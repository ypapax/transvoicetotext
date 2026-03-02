# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['menubar_transcribe.py'],
    pathex=[],
    binaries=[],
    datas=[('mic_icon.png', '.')],
    hiddenimports=['rumps', 'AppKit', 'Foundation'],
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
    name='Voice Transcription',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['mic_icon.png'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Voice Transcription',
)
app = BUNDLE(
    coll,
    name='Voice Transcription.app',
    icon='mic_icon.png',
    bundle_identifier='com.voicetranscription.menubar',
)
