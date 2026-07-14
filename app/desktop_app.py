from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from clara_content_os.automation import (  # noqa: E402
    run_daily_trend_brief,
    run_script_pack_for_approved_topics,
    run_weekly_performance_review,
    run_weekly_topic_meeting_pack,
)
from clara_content_os.onboarding import (  # noqa: E402
    add_personal_material,
    completion_report,
    load_user_profile,
    save_user_profile,
)


class ClaraContentOSApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Clara Content OS")
        self.geometry("1080x720")
        self.minsize(920, 620)
        self.configure(bg="#f6f4ef")
        self.profile = load_user_profile(ROOT)
        self._build_shell()
        self.show_onboarding()

    def _build_shell(self) -> None:
        self.sidebar = tk.Frame(self, bg="#202124", width=220)
        self.sidebar.pack(side="left", fill="y")
        self.main = tk.Frame(self, bg="#f6f4ef")
        self.main.pack(side="right", fill="both", expand=True)

        title = tk.Label(
            self.sidebar,
            text="Clara Content OS",
            fg="white",
            bg="#202124",
            font=("Helvetica", 22, "bold"),
            justify="left",
        )
        title.pack(anchor="w", padx=20, pady=(28, 24))

        buttons = [
            ("个人资料", self.show_onboarding),
            ("真实素材", self.show_materials),
            ("内容管理", self.show_dashboard),
            ("生成示例", self.show_generators),
        ]
        for label, command in buttons:
            btn = tk.Button(
                self.sidebar,
                text=label,
                command=command,
                anchor="w",
                padx=18,
                pady=12,
                relief="flat",
                fg="#f6f4ef",
                bg="#303134",
                activebackground="#3d4043",
                activeforeground="white",
                font=("Helvetica", 13),
            )
            btn.pack(fill="x", padx=12, pady=5)

    def _clear_main(self) -> None:
        for child in self.main.winfo_children():
            child.destroy()

    def _page_title(self, title: str, subtitle: str) -> None:
        tk.Label(self.main, text=title, bg="#f6f4ef", fg="#171717", font=("Helvetica", 26, "bold")).pack(anchor="w", padx=36, pady=(30, 4))
        tk.Label(self.main, text=subtitle, bg="#f6f4ef", fg="#555", font=("Helvetica", 13)).pack(anchor="w", padx=38, pady=(0, 22))

    def show_onboarding(self) -> None:
        self._clear_main()
        self.profile = load_user_profile(ROOT)
        self._page_title("先填写个人资料", "系统会基于这些资料做内容管理；没有确认的经历不会被写进脚本。")

        form = tk.Frame(self.main, bg="#f6f4ef")
        form.pack(fill="both", expand=True, padx=36)

        fields = [
            ("display_name", "你的名字/昵称"),
            ("ip_name", "IP 名称"),
            ("one_sentence_positioning", "一句话定位"),
            ("i_am", "我是"),
            ("i_am_not", "我不是"),
            ("target_audience", "目标用户"),
        ]
        self.profile_entries: dict[str, tk.Text] = {}
        for row, (key, label) in enumerate(fields):
            tk.Label(form, text=label, bg="#f6f4ef", fg="#222", font=("Helvetica", 12, "bold")).grid(row=row, column=0, sticky="nw", pady=8)
            text = tk.Text(form, height=2 if key not in {"one_sentence_positioning", "i_am", "i_am_not"} else 3, width=78, wrap="word", relief="solid", bd=1)
            text.insert("1.0", str(self.profile.get(key, "")))
            text.grid(row=row, column=1, sticky="ew", padx=(18, 0), pady=8)
            self.profile_entries[key] = text
        form.columnconfigure(1, weight=1)

        save = tk.Button(self.main, text="保存个人资料", command=self.save_profile, bg="#111", fg="white", relief="flat", padx=18, pady=10, font=("Helvetica", 13, "bold"))
        save.pack(anchor="e", padx=36, pady=20)

    def save_profile(self) -> None:
        payload = dict(self.profile)
        for key, widget in self.profile_entries.items():
            payload[key] = widget.get("1.0", "end").strip()
        saved = save_user_profile(ROOT, payload)
        messagebox.showinfo("已保存", f"资料状态：{saved['status']}")

    def show_materials(self) -> None:
        self._clear_main()
        self._page_title("补充真实素材", "素材默认不会自动 approved；只有你确认可公开的素材才会进入脚本。")
        frame = tk.Frame(self.main, bg="#f6f4ef")
        frame.pack(fill="both", expand=True, padx=36)

        tk.Label(frame, text="素材标题", bg="#f6f4ef", font=("Helvetica", 12, "bold")).grid(row=0, column=0, sticky="w", pady=8)
        self.material_title = tk.Entry(frame, width=84, relief="solid", bd=1)
        self.material_title.grid(row=0, column=1, sticky="ew", padx=(18, 0), pady=8)

        tk.Label(frame, text="素材类型", bg="#f6f4ef", font=("Helvetica", 12, "bold")).grid(row=1, column=0, sticky="w", pady=8)
        self.material_type = ttk.Combobox(frame, values=["experience", "viewpoint", "startup_update", "health_experiment", "global_observation", "voice"], state="readonly")
        self.material_type.set("experience")
        self.material_type.grid(row=1, column=1, sticky="w", padx=(18, 0), pady=8)

        tk.Label(frame, text="真实内容", bg="#f6f4ef", font=("Helvetica", 12, "bold")).grid(row=2, column=0, sticky="nw", pady=8)
        self.material_details = tk.Text(frame, height=8, width=84, wrap="word", relief="solid", bd=1)
        self.material_details.grid(row=2, column=1, sticky="ew", padx=(18, 0), pady=8)

        tk.Label(frame, text="公开边界", bg="#f6f4ef", font=("Helvetica", 12, "bold")).grid(row=3, column=0, sticky="nw", pady=8)
        self.material_boundaries = tk.Text(frame, height=4, width=84, wrap="word", relief="solid", bd=1)
        self.material_boundaries.grid(row=3, column=1, sticky="ew", padx=(18, 0), pady=8)

        tk.Label(frame, text="确认状态", bg="#f6f4ef", font=("Helvetica", 12, "bold")).grid(row=4, column=0, sticky="w", pady=8)
        self.material_status = ttk.Combobox(frame, values=["needs_clara_input", "user_confirmed", "approved", "do_not_use"], state="readonly")
        self.material_status.set("needs_clara_input")
        self.material_status.grid(row=4, column=1, sticky="w", padx=(18, 0), pady=8)

        frame.columnconfigure(1, weight=1)
        tk.Button(self.main, text="保存素材", command=self.save_material, bg="#111", fg="white", relief="flat", padx=18, pady=10, font=("Helvetica", 13, "bold")).pack(anchor="e", padx=36, pady=20)

    def save_material(self) -> None:
        title = self.material_title.get().strip()
        details = self.material_details.get("1.0", "end").strip()
        if not title or not details:
            messagebox.showwarning("还缺内容", "请至少填写素材标题和真实内容。")
            return
        saved = add_personal_material(
            ROOT,
            {
                "title": title,
                "type": self.material_type.get(),
                "details": details,
                "usable_boundaries": self.material_boundaries.get("1.0", "end").strip(),
                "verification_status": self.material_status.get(),
                "source_note": "Desktop App input",
            },
        )
        messagebox.showinfo("已保存素材", f"素材 ID：{saved['id']}\n状态：{saved['verification_status']}")
        self.show_materials()

    def show_dashboard(self) -> None:
        self._clear_main()
        self._page_title("内容管理首页", "先看资料完整度，再决定是否进入选题和脚本生产。")
        report = completion_report(ROOT)
        card = tk.Frame(self.main, bg="white", relief="solid", bd=1)
        card.pack(fill="x", padx=36, pady=12)
        lines = [
            f"资料状态：{report['profile_status']}",
            f"已确认个人素材：{report['approved_personal_material_count']} 条",
            f"是否达到最小素材量：{'是' if report['checks']['has_enough_minimum_materials'] else '否'}",
        ]
        if report["missing"]:
            lines.append("需要补充：")
            lines.extend([f"- {item}" for item in report["missing"]])
        tk.Label(card, text="\n".join(lines), bg="white", fg="#222", justify="left", anchor="w", font=("Helvetica", 14)).pack(fill="x", padx=20, pady=18)

    def show_generators(self) -> None:
        self._clear_main()
        self._page_title("生成示例输出", "这些按钮会调用现有工作流，在 examples 目录生成 JSON 与 Markdown。")
        actions = [
            ("生成每日趋势简报", lambda: run_daily_trend_brief(ROOT)),
            ("生成周选题会议包", lambda: run_weekly_topic_meeting_pack(ROOT, "2026-W29")),
            ("生成 approved 脚本包", lambda: run_script_pack_for_approved_topics(ROOT)),
            ("生成周复盘报告", lambda: run_weekly_performance_review(ROOT, "2026-W29")),
        ]
        for label, action in actions:
            tk.Button(self.main, text=label, command=lambda a=action, l=label: self.run_action(a, l), bg="#111", fg="white", relief="flat", padx=18, pady=12, font=("Helvetica", 13, "bold")).pack(anchor="w", padx=36, pady=9)

    def run_action(self, action, label: str) -> None:
        try:
            action()
        except Exception as exc:  # pragma: no cover - UI feedback
            messagebox.showerror("生成失败", str(exc))
            return
        messagebox.showinfo("生成完成", f"{label} 已完成，结果在 examples 目录。")


if __name__ == "__main__":
    app = ClaraContentOSApp()
    app.mainloop()
