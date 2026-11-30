"""Tkinter front-end for the To-Do List application.

The graphical layer is a thin adapter over :mod:`todo`: it never contains a
business rule.  Every command delegates to :class:`todo.TaskManager`, saves the
result atomically and then refreshes the view, exactly like the command-line
front-end does.
"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import messagebox, ttk

from todo import DEFAULT_PRIORITY, PRIORITIES, Task, TaskManager, TodoError

DEFAULT_FILE = Path("tasks.json")

COLORS = {
    "background": "#F3F6FB",
    "surface": "#FFFFFF",
    "surface_alt": "#F8FAFC",
    "primary": "#4F46E5",
    "primary_hover": "#4338CA",
    "text": "#172033",
    "muted": "#697386",
    "border": "#E1E7F0",
    "green": "#15803D",
    "red": "#B42318",
    "orange": "#B54708",
    "blue_soft": "#EEF2FF",
    "green_soft": "#ECFDF3",
    "red_soft": "#FEF3F2",
}


class TaskListApp:
    """Desktop interface around the TaskManager domain service."""

    def __init__(self, root: tk.Tk, file_path: str | Path = DEFAULT_FILE) -> None:
        self.root = root
        self.file_path = Path(file_path)
        self.selected_id: int | None = None
        self.load_error: Exception | None = None

        try:
            self.manager = TaskManager.load(self.file_path)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self.manager = TaskManager()
            self.load_error = exc

        self.root.title("Taskflow — Agile XP To-Do")
        self.root.geometry("980x640")
        self.root.minsize(780, 540)
        self.root.configure(bg=COLORS["background"])

        self._configure_style()
        self._build_widgets()
        self.refresh()
        if self.load_error is not None:
            self.root.after_idle(self._show_load_error)

    # ------------------------------------------------------------------ #
    # Styling
    # ------------------------------------------------------------------ #
    def _configure_style(self) -> None:
        families = set(tkfont.families(self.root))
        family = next(
            (
                name
                for name in (
                    "Inter",
                    "Segoe UI",
                    "SF Pro Display",
                    "DejaVu Sans",
                    "Noto Sans",
                    "Liberation Sans",
                )
                if name in families
            ),
            "TkDefaultFont",
        )
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            try:
                tkfont.nametofont(name).configure(family=family)
            except tk.TclError:
                pass

        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("App.TFrame", background=COLORS["background"])
        style.configure("Surface.TFrame", background=COLORS["surface"])
        style.configure(
            "Title.TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("TkDefaultFont", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("TkDefaultFont", 10),
        )
        style.configure(
            "Section.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("TkDefaultFont", 12, "bold"),
        )
        style.configure(
            "Field.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["muted"],
            font=("TkDefaultFont", 8, "bold"),
        )
        style.configure(
            "Status.TLabel",
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("TkDefaultFont", 9),
        )
        style.configure(
            "Primary.TButton",
            background=COLORS["primary"],
            foreground="white",
            borderwidth=0,
            padding=(14, 8),
            font=("TkDefaultFont", 10, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("active", COLORS["primary_hover"])],
            foreground=[("disabled", "#C7CCD8")],
        )
        style.configure(
            "Secondary.TButton",
            background=COLORS["surface_alt"],
            foreground=COLORS["text"],
            borderwidth=1,
            padding=(12, 7),
        )
        style.map("Secondary.TButton", background=[("active", COLORS["blue_soft"])])
        style.configure(
            "Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=30,
            borderwidth=1,
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["surface_alt"],
            foreground=COLORS["muted"],
            font=("TkDefaultFont", 9, "bold"),
            padding=(6, 8),
        )
        style.map(
            "Treeview",
            background=[("selected", COLORS["blue_soft"])],
            foreground=[("selected", COLORS["text"])],
        )
        style.configure("TCombobox", padding=5)

    # ------------------------------------------------------------------ #
    # Layout
    # ------------------------------------------------------------------ #
    def _build_widgets(self) -> None:
        shell = ttk.Frame(self.root, style="App.TFrame", padding=(24, 20))
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(0, weight=0, minsize=310)
        shell.columnconfigure(1, weight=1)
        shell.rowconfigure(1, weight=1)

        header = ttk.Frame(shell, style="App.TFrame")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        ttk.Label(header, text="Taskflow", style="Title.TLabel").pack(side="left")
        ttk.Label(
            header,
            text="   Agile XP To-Do — add, edit, complete, search",
            style="Subtitle.TLabel",
        ).pack(side="left", pady=(10, 0))

        self._build_editor(shell)
        self._build_list(shell)

        footer = ttk.Frame(shell, style="App.TFrame")
        footer.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(footer, textvariable=self.status_var, style="Status.TLabel").pack(
            side="left"
        )
        self.stats_var = tk.StringVar()
        ttk.Label(footer, textvariable=self.stats_var, style="Status.TLabel").pack(
            side="right"
        )

    def _build_editor(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Surface.TFrame", padding=(18, 16))
        panel.grid(row=1, column=0, sticky="nsew", padx=(0, 16))
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="Task details", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(panel, text="TITLE", style="Field.TLabel").grid(
            row=1, column=0, sticky="w", pady=(14, 3)
        )
        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(panel, textvariable=self.title_var)
        self.title_entry.grid(row=2, column=0, sticky="ew", ipady=4)

        ttk.Label(panel, text="PRIORITY", style="Field.TLabel").grid(
            row=3, column=0, sticky="w", pady=(12, 3)
        )
        self.priority_var = tk.StringVar(value=DEFAULT_PRIORITY)
        ttk.Combobox(
            panel,
            textvariable=self.priority_var,
            values=PRIORITIES,
            state="readonly",
        ).grid(row=4, column=0, sticky="ew", ipady=2)

        actions = ttk.Frame(panel, style="Surface.TFrame")
        actions.grid(row=5, column=0, sticky="ew", pady=(18, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        ttk.Button(
            actions, text="Add task", style="Primary.TButton", command=self.add_task
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Button(
            actions, text="Save changes", style="Secondary.TButton", command=self.update_task
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(
            actions, text="Complete", style="Secondary.TButton", command=self.complete_task
        ).grid(row=1, column=1, sticky="ew", padx=(4, 0))
        ttk.Button(
            actions, text="Delete", style="Secondary.TButton", command=self.delete_task
        ).grid(row=2, column=0, sticky="ew", padx=(0, 4), pady=(8, 0))
        ttk.Button(
            actions, text="Clear", style="Secondary.TButton", command=self.clear_form
        ).grid(row=2, column=1, sticky="ew", padx=(4, 0), pady=(8, 0))

        ttk.Label(
            panel,
            text="Select a task in the list to load it here.\n"
            "Double-click the status cell to toggle completion.",
            style="Status.TLabel",
        ).grid(row=6, column=0, sticky="w", pady=(18, 0))

    def _build_list(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Surface.TFrame", padding=(18, 16))
        panel.grid(row=1, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        top = ttk.Frame(panel, style="Surface.TFrame")
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(0, weight=1)
        ttk.Label(top, text="My tasks", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        search = ttk.Entry(top, textvariable=self.search_var)
        search.grid(row=0, column=1, sticky="e", ipady=3, ipadx=4)
        ttk.Label(panel, text="Search by title", style="Status.TLabel").grid(
            row=1, column=0, sticky="e"
        )

        columns = ("id", "title", "priority", "status")
        self.tree = ttk.Treeview(
            panel, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="TASK")
        self.tree.heading("priority", text="PRIORITY")
        self.tree.heading("status", text="STATUS")
        self.tree.column("id", width=46, anchor="center", stretch=False)
        self.tree.column("title", width=330, anchor="w")
        self.tree.column("priority", width=90, anchor="center", stretch=False)
        self.tree.column("status", width=96, anchor="center", stretch=False)
        self.tree.grid(row=2, column=0, sticky="nsew", pady=(10, 0))

        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=2, column=1, sticky="ns", pady=(10, 0))
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.tag_configure("done", foreground=COLORS["muted"])
        self.tree.tag_configure("high", foreground=COLORS["red"])
        self.tree.tag_configure("medium", foreground=COLORS["orange"])
        self.tree.tag_configure("low", foreground=COLORS["green"])
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", self._on_double_click)
        self.tree.bind("<Return>", lambda _event: self.complete_task())

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _show_load_error(self) -> None:
        messagebox.showwarning(
            "Tasks could not be loaded",
            f"The task file could not be read:\n{self.file_path}\n\n"
            "Starting with an empty list. Saving new changes will replace the "
            f"unreadable file.\n\nDetails: {self.load_error}",
            parent=self.root,
        )

    def _save(self) -> None:
        try:
            self.manager.save(self.file_path)
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc), parent=self.root)

    def _message(self, text: str) -> None:
        self.status_var.set(text)

    def _selected_task(self) -> Task | None:
        if self.selected_id is None:
            messagebox.showinfo(
                "No task selected",
                "Select a task in the list first.",
                parent=self.root,
            )
            return None
        try:
            return self.manager.get(self.selected_id)
        except TodoError:
            return None

    def clear_form(self) -> None:
        self.selected_id = None
        self.title_var.set("")
        self.priority_var.set(DEFAULT_PRIORITY)
        self.tree.selection_remove(self.tree.selection())
        self._message("Form cleared.")

    # ------------------------------------------------------------------ #
    # Commands
    # ------------------------------------------------------------------ #
    def add_task(self) -> None:
        try:
            task = self.manager.add(self.title_var.get(), self.priority_var.get())
        except TodoError as exc:
            messagebox.showerror("Invalid task", str(exc), parent=self.root)
            return
        self._save()
        self.clear_form()
        self.refresh()
        self._message(f'Added "{task.title}" ({task.priority}).')

    def update_task(self) -> None:
        task = self._selected_task()
        if task is None:
            return
        try:
            self.manager.update(
                task.id,
                title=self.title_var.get(),
                priority=self.priority_var.get(),
            )
        except TodoError as exc:
            messagebox.showerror("Invalid task", str(exc), parent=self.root)
            return
        self._save()
        self.refresh()
        self._message(f'Updated "{task.title}".')

    def complete_task(self) -> None:
        task = self._selected_task()
        if task is None:
            return
        self.manager.complete(task.id)
        self._save()
        self.refresh()
        self._message(f'Completed "{task.title}".')

    def delete_task(self) -> None:
        task = self._selected_task()
        if task is None:
            return
        if not messagebox.askyesno(
            "Delete task", f'Delete "{task.title}"?', parent=self.root
        ):
            return
        self.manager.delete(task.id)
        self._save()
        self.clear_form()
        self.refresh()
        self._message(f'Deleted "{task.title}".')

    # ------------------------------------------------------------------ #
    # View synchronisation
    # ------------------------------------------------------------------ #
    def _on_select(self, _event: tk.Event) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        task_id = int(selection[0])
        task = self.manager.get(task_id)
        self.selected_id = task.id
        self.title_var.set(task.title)
        self.priority_var.set(task.priority)
        self._message(f"Selected: {task.title}")

    def _on_double_click(self, event: tk.Event) -> None:
        row = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)
        if row and column == "#4":
            self.selected_id = int(row)
            task = self.manager.get(self.selected_id)
            if task.done:
                messagebox.showinfo(
                    "Already completed",
                    f'"{task.title}" is already completed.',
                    parent=self.root,
                )
                return
            self.complete_task()

    def refresh(self) -> None:
        keyword = self.search_var.get().strip()
        tasks = self.manager.search(keyword) if keyword else self.manager.all()

        self.tree.delete(*self.tree.get_children())
        for task in tasks:
            status = "Done" if task.done else "Open"
            tags = ["done"] if task.done else [task.priority.lower()]
            self.tree.insert(
                "",
                "end",
                iid=str(task.id),
                values=(task.id, task.title, task.priority, status),
                tags=tuple(tags),
            )

        stats = self.manager.stats()
        self.stats_var.set(
            f"{stats['total']} task(s) · {stats['done']} done · {stats['open']} open"
        )
        if keyword and not tasks:
            self._message(f'No tasks match "{keyword}".')
        elif keyword:
            self._message(f'{len(tasks)} result(s) for "{keyword}".')


def main() -> None:
    root = tk.Tk()
    TaskListApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
