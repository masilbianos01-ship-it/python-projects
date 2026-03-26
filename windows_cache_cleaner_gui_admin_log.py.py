import os
import sys
import shutil
import platform
import ctypes
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

LOG_FILE = Path.cwd() / "cache_cleaner.log"


def log(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG_FILE.write_text(
        LOG_FILE.read_text() + f"[{timestamp}] {message}\n"
        if LOG_FILE.exists()
        else f"[{timestamp}] {message}\n",
        encoding="utf-8",
    )


def is_windows() -> bool:
    return platform.system() == "Windows"


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def relaunch_as_admin() -> None:
    params = " ".join(f'"{arg}"' for arg in sys.argv)
    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        params,
        None,
        1,
    )
    sys.exit(0)


def get_cache_paths() -> list[Path]:
    paths = []

    if os.environ.get("TEMP"):
        paths.append(Path(os.environ["TEMP"]))

    paths.append(Path(r"C:\Windows\Temp"))
    paths.append(Path.home() / "AppData" / "Local" / "Temp")

    return paths


def count_items(path: Path) -> int:
    try:
        return sum(1 for _ in path.rglob("*"))
    except Exception:
        return 0


def clean_path(path: Path) -> None:
    if not path.exists():
        log(f"SKIP (not found): {path}")
        return

    for item in path.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                item.unlink()
                log(f"DELETED FILE: {item}")
            elif item.is_dir():
                shutil.rmtree(item)
                log(f"DELETED DIR: {item}")
        except PermissionError:
            log(f"SKIP (permission): {item}")
        except Exception as exc:
            log(f"ERROR ({exc}): {item}")


class CacheCleanerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Windows Safe Cache Cleaner (Admin)")
        self.root.geometry("540x450")
        self.root.resizable(False, False)

        self.paths = get_cache_paths()
        self._build_ui()

    def _build_ui(self) -> None:
        tk.Label(
            self.root,
            text="Windows Safe Cache Cleaner",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=10)

        info = (
            "🛡️ Antivirus: Πιθανό scan (φυσιολογικό)\n"
            "🧑‍💻 Admin: ΕΝΕΡΓΟ (auto-elevation)\n"
            "🔁 Γλώσσα Windows: ΜΟΝΟ χειροκίνητα\n"
            "📝 Log: cache_cleaner.log\n"
        )

        tk.Label(self.root, text=info, justify="left").pack()

        self.preview_box = tk.Text(self.root, height=9, width=62)
        self.preview_box.pack(pady=10)
        self.preview_box.config(state="disabled")

        self.progress = ttk.Progressbar(
            self.root,
            orient="horizontal",
            length=420,
            mode="determinate",
        )
        self.progress.pack(pady=10)

        frame = tk.Frame(self.root)
        frame.pack(pady=10)

        tk.Button(frame, text="Preview", width=15, command=self.preview).grid(
            row=0, column=0, padx=10
        )
        tk.Button(frame, text="Clean", width=15, command=self.confirm).grid(
            row=0, column=1, padx=10
        )

    def preview(self) -> None:
        self.preview_box.config(state="normal")
        self.preview_box.delete("1.0", tk.END)

        for path in self.paths:
            if path.exists():
                self.preview_box.insert(
                    tk.END, f"✔ {path} → {count_items(path)} items\n"
                )
            else:
                self.preview_box.insert(
                    tk.END, f"✖ {path} → not found\n"
                )

        self.preview_box.config(state="disabled")

    def confirm(self) -> None:
        if not messagebox.askyesno(
            "Confirm",
            "Proceed with cache cleaning?\n\n"
            "All actions will be logged.",
        ):
            return

        self.clean()

    def clean(self) -> None:
        log("=== CLEAN START ===")
        self.progress["maximum"] = len(self.paths)
        self.progress["value"] = 0

        for idx, path in enumerate(self.paths, start=1):
            clean_path(path)
            self.progress["value"] = idx
            self.root.update_idletasks()

        log("=== CLEAN END ===")

        messagebox.showinfo(
            "Done",
            "Cache cleaned safely.\n\n"
            "Log file:\ncache_cleaner.log\n\n"
            "French language:\n"
            "Settings → Time & Language → Language & Region",
        )


def main() -> None:
    if not is_windows():
        raise EnvironmentError("Windows only.")

    if not is_admin():
        relaunch_as_admin()

    root = tk.Tk()
    CacheCleanerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
