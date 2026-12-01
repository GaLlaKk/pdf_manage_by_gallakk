import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tkinterdnd2 import DND_FILES

from pdf_manager_service import export_pdf_to_images


class ExportImagesTabMixin:
    """Export-to-images tab application behavior."""

    def build_export_images_tab(self):
        self.export_title_label = tk.Label(
            self.export_images_tab,
            text=self.t("export_title"),
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=15,
            pady=12,
        )
        self.export_title_label.pack(fill="x")

        input_frame = tk.Frame(self.export_images_tab, padx=15, pady=5)
        input_frame.pack(fill="x")
        self.export_input_label = tk.Label(input_frame, text=self.t("pdf_file_label"), width=16, anchor="w")
        self.export_input_label.pack(side="left")
        self.export_source_entry = tk.Entry(input_frame, textvariable=self.export_source_var, width=60)
        self.export_source_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.export_source_entry.drop_target_register(DND_FILES)
        self.export_source_entry.dnd_bind("<<Drop>>", self.on_export_source_drop)
        self.export_choose_file_button = ttk.Button(
            input_frame,
            text=self.t("browse"),
            command=self.choose_export_source,
        )
        self.export_choose_file_button.pack(side="left")

        output_dir_frame = tk.Frame(self.export_images_tab, padx=15, pady=5)
        output_dir_frame.pack(fill="x")
        self.export_output_dir_label = tk.Label(output_dir_frame, text=self.t("output_dir_label"), width=16, anchor="w")
        self.export_output_dir_label.pack(side="left")
        self.export_output_dir_entry = tk.Entry(output_dir_frame, textvariable=self.export_output_dir_var, width=60)
        self.export_output_dir_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.export_output_dir_entry.drop_target_register(DND_FILES)
        self.export_output_dir_entry.dnd_bind("<<Drop>>", self.on_export_output_drop)
        self.export_choose_output_dir_button = ttk.Button(
            output_dir_frame,
            text=self.t("choose"),
            command=self.choose_export_output_dir,
        )
        self.export_choose_output_dir_button.pack(side="left")

        name_frame = tk.Frame(self.export_images_tab, padx=15, pady=5)
        name_frame.pack(fill="x")
        self.export_name_label = tk.Label(name_frame, text=self.t("export_name_label"), width=16, anchor="w")
        self.export_name_label.pack(side="left")
        self.export_name_entry = tk.Entry(name_frame, textvariable=self.export_name_var, width=60)
        self.export_name_entry.pack(side="left", fill="x", expand=True, padx=10)

        format_frame = tk.Frame(self.export_images_tab, padx=15, pady=5)
        format_frame.pack(fill="x")
        self.export_format_label = tk.Label(format_frame, text=self.t("export_format_label"), width=16, anchor="w")
        self.export_format_label.pack(side="left")
        self.export_format_combo = ttk.Combobox(
            format_frame,
            textvariable=self.export_format_var,
            values=("png", "jpeg", "webp"),
            state="readonly",
            width=12,
        )
        self.export_format_combo.pack(side="left")

        pages_frame = tk.Frame(self.export_images_tab, padx=15, pady=5)
        pages_frame.pack(fill="x")
        self.export_pages_label = tk.Label(pages_frame, text=self.t("export_pages_label"), width=16, anchor="w")
        self.export_pages_label.pack(side="left")
        options_frame = tk.Frame(pages_frame)
        options_frame.pack(side="left", fill="x", expand=True)
        self.export_all_pages_radio = tk.Radiobutton(
            options_frame,
            text=self.t("export_all_pages"),
            variable=self.export_pages_mode_var,
            value="all",
            command=self.on_export_page_mode_change,
        )
        self.export_all_pages_radio.pack(anchor="w")
        self.export_custom_pages_radio = tk.Radiobutton(
            options_frame,
            text=self.t("export_custom_pages"),
            variable=self.export_pages_mode_var,
            value="custom",
            command=self.on_export_page_mode_change,
        )
        self.export_custom_pages_radio.pack(anchor="w")
        self.export_pages_entry = tk.Entry(options_frame, textvariable=self.export_pages_var, width=45)
        self.export_pages_entry.pack(anchor="w", pady=(2, 0))
        self.export_pages_hint_label = tk.Label(
            options_frame,
            text=self.t("export_pages_hint"),
            justify="left",
            fg="#444444",
        )
        self.export_pages_hint_label.pack(anchor="w", pady=(2, 0))

        self.export_compression_label = tk.Label(
            self.export_images_tab,
            text=self.t("compress_mode_label"),
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=15,
            pady=10,
        )
        self.export_compression_label.pack(fill="x")
        compression_frame = tk.Frame(self.export_images_tab, padx=15)
        compression_frame.pack(fill="x")
        self.export_compression_low = tk.Radiobutton(
            compression_frame,
            text=self.t("export_compression_low"),
            variable=self.export_compression_var,
            value="low",
        )
        self.export_compression_low.pack(anchor="w")
        self.export_compression_balanced = tk.Radiobutton(
            compression_frame,
            text=self.t("compress_balanced"),
            variable=self.export_compression_var,
            value="balanced",
        )
        self.export_compression_balanced.pack(anchor="w")
        self.export_compression_high = tk.Radiobutton(
            compression_frame,
            text=self.t("export_compression_high"),
            variable=self.export_compression_var,
            value="high",
        )
        self.export_compression_high.pack(anchor="w")

        buttons_frame = tk.Frame(self.export_images_tab, padx=15, pady=10)
        buttons_frame.pack(fill="x")
        self.export_button = tk.Button(
            buttons_frame,
            text=self.t("export_button"),
            command=self.export_selected_pdf_as_images,
            width=20,
        )
        self.export_button.pack(side="right")

        self.on_export_page_mode_change()

    def choose_export_source(self):
        file_path = filedialog.askopenfilename(
            title=self.t("export_choose_pdf"),
            filetypes=[(self.t("files_filter"), "*.pdf"), (self.t("all_files"), "*.*")],
        )
        if file_path:
            self.load_export_source(file_path)

    def load_export_source(self, file_path):
        def source_loaded(_page_count):
            self.export_source_var.set(file_path)
            if not self.export_output_dir_var.get().strip():
                self.export_output_dir_var.set(os.path.dirname(file_path))
            if not self.export_name_var.get().strip():
                self.export_name_var.set(os.path.splitext(os.path.basename(file_path))[0])

        self.run_with_loading(
            self.t("export_button"),
            lambda: self.read_pdf_page_count(file_path),
            source_loaded,
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("export_fail", error=error),
            ),
        )

    def on_export_source_drop(self, event):
        try:
            paths = self.export_source_entry.tk.splitlist(event.data)
        except tk.TclError:
            paths = []
        if not paths:
            return ""

        dropped_file = paths[0]
        if not dropped_file.lower().endswith(".pdf"):
            messagebox.showwarning(self.t("pdf_required"), self.t("pdf_valid_required"))
            return ""
        self.load_export_source(dropped_file)
        return ""

    def choose_export_output_dir(self):
        directory = filedialog.askdirectory(title=self.t("choose_output_dir"))
        if directory:
            self.export_output_dir_var.set(directory)

    def on_export_output_drop(self, event):
        try:
            paths = self.export_output_dir_entry.tk.splitlist(event.data)
        except tk.TclError:
            paths = []
        if not paths:
            return ""

        dropped_path = paths[0]
        if os.path.isdir(dropped_path):
            self.export_output_dir_var.set(dropped_path)
        else:
            self.export_output_dir_var.set(os.path.dirname(dropped_path))
        return ""

    def on_export_page_mode_change(self):
        state = tk.NORMAL if self.export_pages_mode_var.get() == "custom" else tk.DISABLED
        self.export_pages_entry.config(state=state)

    def export_selected_pdf_as_images(self):
        pdf_path = self.export_source_var.get().strip()
        if not pdf_path:
            messagebox.showwarning(self.t("no_selection"), self.t("export_select_pdf"))
            return
        if not pdf_path.lower().endswith(".pdf") or not os.path.isfile(pdf_path):
            messagebox.showerror(self.t("invalid_pdf"), self.t("not_a_pdf"))
            return

        output_dir = self.export_output_dir_var.get().strip() or os.path.dirname(pdf_path)
        output_name = self.export_name_var.get().strip()
        if not output_name:
            output_name = os.path.splitext(os.path.basename(pdf_path))[0]
            self.export_name_var.set(output_name)

        page_selection = None
        if self.export_pages_mode_var.get() == "custom":
            page_selection = self.export_pages_var.get().strip()
            if not page_selection:
                messagebox.showwarning(self.t("app_error"), self.t("export_invalid_pages"))
                return

        export_format = self.export_format_var.get().strip().lower()
        compression = self.export_compression_var.get()

        def export_images():
            return export_pdf_to_images(
                pdf_path,
                output_dir=output_dir,
                output_name=output_name,
                image_format=export_format,
                compression_level=compression,
                page_selection=page_selection,
            )

        def export_complete(created_files):
            messagebox.showinfo(
                self.t("export_success"),
                self.t(
                    "export_success_details",
                    count=len(created_files),
                    path=output_dir,
                ),
            )

        self.run_with_loading(
            self.t("export_button"),
            export_images,
            export_complete,
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("export_fail", error=error),
            ),
        )
