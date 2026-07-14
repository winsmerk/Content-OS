from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    import tkinter  # noqa: F401
except ModuleNotFoundError:
    print("未检测到 _tkinter，自动启动本地浏览器版 App。")
    from local_web_app import run

    run()
else:
    from desktop_app import ClaraContentOSApp

    app = ClaraContentOSApp()
    app.mainloop()
