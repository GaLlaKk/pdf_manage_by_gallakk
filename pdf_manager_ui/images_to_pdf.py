import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import ClassVar

from tkinterdnd2 import DND_FILES

from pdf_manager_service import convert_images_to_pdf, is_image_file


class ImagesToPdfTabMixin:
    """Images-to-PDF tab application behavior."""

    IMAGE_FILE_TYPES: ClassVar[tuple[tuple[str, str], ...]] = (
        ("Image files", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.webp"),
        ("All files", "*.*"),
    )

    def build_images_to_pdf_tab(self):
        self.images_to_pdf_title_label = tk.Label(
            self.images_to_pdf_tab,
            text=self.t("images_to_pdf_title"),
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=15,
            pady=12,
        )
        self.images_to_pdf_title_label.pack(fill="x")

        actions_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=5)
        actions_frame.pack(fill="x")
        self.images_to_pdf_add_button = tk.Button(
            actions_frame,
            text=self.t("select_images"),
            command=self.select_images_to_convert,
            width=20,
        )
        self.images_to_pdf_add_button.pack(side="left")
        self.images_to_pdf_remove_button = tk.Button(
            actions_frame,
            text=self.t("remove_selection"),
            command=self.remove_selected_images_to_convert,
            width=20,
        )
        self.images_to_pdf_remove_button.pack(side="left", padx=10)

        list_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=5)
        list_frame.pack(fill="both", expand=True)
        self.images_to_pdf_listbox = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            height=10,
            font=("Segoe UI", 10),
        )
        self.images_to_pdf_listbox.pack(fill="both", expand=True)
        self.images_to_pdf_listbox.config(bg="#f7f7f7")
        self.images_to_pdf_listbox.drop_target_register(DND_FILES)
        self.images_to_pdf_listbox.dnd_bind("<<Drop>>", self.on_images_to_pdf_drop)
        self.images_to_pdf_listbox.bind("<Button-1>", self.clear_images_to_pdf_placeholder)

        format_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=5)
        format_frame.pack(fill="x")
        self.images_to_pdf_format_label = tk.Label(
            format_frame,
            text=self.t("page_format_label"),
            width=16,
            anchor="w",
        )
        self.images_to_pdf_format_label.pack(side="left")
        self.images_to_pdf_format_combo = ttk.Combobox(
            format_frame,
            textvariable=self.images_to_pdf_format_var,
            values=("A4", "A3"),
            state="readonly",
            width=10,
        )
        self.images_to_pdf_format_combo.pack(side="left")

        orientation_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=5)
        orientation_frame.pack(fill="x")
        self.images_to_pdf_orientation_label = tk.Label(
            orientation_frame,
            text=self.t("page_orientation_label"),
            width=16,
            anchor="w",
        )
        self.images_to_pdf_orientation_label.pack(side="left")
        self.images_to_pdf_orientation_auto_radio = tk.Radiobutton(
            orientation_frame,
            text=self.t("page_orientation_auto"),
            variable=self.images_to_pdf_orientation_var,
            value="auto",
        )
        self.images_to_pdf_orientation_auto_radio.pack(side="left")
        self.images_to_pdf_orientation_portrait_radio = tk.Radiobutton(
            orientation_frame,
            text=self.t("page_orientation_portrait"),
            variable=self.images_to_pdf_orientation_var,
            value="portrait",
        )
        self.images_to_pdf_orientation_portrait_radio.pack(side="left", padx=(10, 0))
        self.images_to_pdf_orientation_landscape_radio = tk.Radiobutton(
            orientation_frame,
            text=self.t("page_orientation_landscape"),
            variable=self.images_to_pdf_orientation_var,
            value="landscape",
        )
        self.images_to_pdf_orientation_landscape_radio.pack(side="left", padx=(10, 0))

        output_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=5)
        output_frame.pack(fill="x")
        self.images_to_pdf_output_label = tk.Label(
            output_frame,
            text=self.t("output_file_label"),
            width=16,
            anchor="w",
        )
        self.images_to_pdf_output_label.pack(side="left")
        self.images_to_pdf_output_entry = tk.Entry(
            output_frame,
            textvariable=self.images_to_pdf_output_var,
            width=60,
        )
        self.images_to_pdf_output_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.images_to_pdf_choose_output_button = ttk.Button(
            output_frame,
            text=self.t("choose"),
            command=self.choose_images_to_pdf_output,
        )
        self.images_to_pdf_choose_output_button.pack(side="left")

        button_frame = tk.Frame(self.images_to_pdf_tab, padx=15, pady=10)
        button_frame.pack(fill="x")
        self.images_to_pdf_convert_button = tk.Button(
            button_frame,
            text=self.t("images_to_pdf_button"),
            command=self.convert_selected_images_to_pdf,
            width=22,
        )
        self.images_to_pdf_convert_button.pack(side="right")

        self.refresh_images_to_pdf_list()

    def _is_supported_image_path(self, file_path):
        _, extension = os.path.splitext(file_path)
        return extension.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

    def select_images_to_convert(self):
        paths = filedialog.askopenfilenames(
            title=self.t("select_images"),
            filetypes=self.IMAGE_FILE_TYPES,
        )
        if not paths:
            return
        self.add_images_to_convert(paths)

    def on_images_to_pdf_drop(self, event):
        try:
            paths = self.images_to_pdf_listbox.tk.splitlist(event.data)
        except tk.TclError:
            paths = []

        if not paths:
            return ""
        self.add_images_to_convert(paths)
        return ""

    def add_images_to_convert(self, paths):
        image_paths = []
        for path in paths:
            if os.path.isfile(path) and self._is_supported_image_path(path):
                image_paths.append(path)

        if not image_paths:
            messagebox.showwarning(self.t("image_required"), self.t("drop_images_only"))
            return

        for path in image_paths:
            if path not in self.images_to_pdf_files:
                self.images_to_pdf_files.append(path)

        if self.images_to_pdf_files and not self.images_to_pdf_output_var.get().strip():
            first_image = self.images_to_pdf_files[0]
            base_name = os.path.splitext(os.path.basename(first_image))[0]
            self.images_to_pdf_output_var.set(os.path.join(os.path.dirname(first_image), f"{base_name}.pdf"))

        self.refresh_images_to_pdf_list()

    def clear_images_to_pdf_placeholder(self, event=None):
        if self.images_to_pdf_files:
            return
        self.images_to_pdf_listbox.delete(0, tk.END)

    def remove_selected_images_to_convert(self):
        indexes = list(self.images_to_pdf_listbox.curselection())
        if not indexes:
            return
        for index in sorted(indexes, reverse=True):
            del self.images_to_pdf_files[index]
        self.refresh_images_to_pdf_list()

    def refresh_images_to_pdf_list(self):
        self.images_to_pdf_listbox.delete(0, tk.END)
        if not self.images_to_pdf_files:
            self.images_to_pdf_listbox.insert(tk.END, self.t("drop_images_hint"))
            self.images_to_pdf_listbox.config(bg="#f7f7f7")
            self.images_to_pdf_remove_button.config(state=tk.DISABLED)
        else:
            for path in self.images_to_pdf_files:
                self.images_to_pdf_listbox.insert(tk.END, os.path.basename(path))
            self.images_to_pdf_listbox.config(bg="white")
            self.images_to_pdf_remove_button.config(state=tk.NORMAL)

    def choose_images_to_pdf_output(self):
        initial_path = self.images_to_pdf_output_var.get().strip()
        initial_dir = os.path.dirname(initial_path) if initial_path else os.getcwd()
        initial_name = os.path.basename(initial_path) if initial_path else "images.pdf"
        output_path = filedialog.asksaveasfilename(
            title=self.t("images_to_pdf_save_pdf"),
            initialdir=initial_dir,
            initialfile=initial_name,
            defaultextension=".pdf",
            filetypes=[(self.t("files_filter"), "*.pdf")],
        )
        if output_path:
            self.images_to_pdf_output_var.set(output_path)

    def convert_selected_images_to_pdf(self):
        if not self.images_to_pdf_files:
            messagebox.showwarning(self.t("no_selection"), self.t("images_to_pdf_select_images"))
            return

        image_files = [path for path in self.images_to_pdf_files if is_image_file(path)]
        if len(image_files) != len(self.images_to_pdf_files):
            messagebox.showerror(self.t("image_required"), self.t("drop_images_only"))
            return

        output_path = self.images_to_pdf_output_var.get().strip()
        if not output_path:
            first_image = image_files[0]
            output_path = os.path.join(
                os.path.dirname(first_image),
                f"{os.path.splitext(os.path.basename(first_image))[0]}.pdf",
            )
            self.images_to_pdf_output_var.set(output_path)
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"
            self.images_to_pdf_output_var.set(output_path)

        page_format = self.images_to_pdf_format_var.get().strip().lower()
        orientation = self.images_to_pdf_orientation_var.get()

        def convert():
            return convert_images_to_pdf(
                image_files,
                output_path=output_path,
                page_format=page_format,
                orientation=orientation,
            )

        def conversion_complete(path):
            messagebox.showinfo(
                self.t("images_to_pdf_success"),
                self.t("images_to_pdf_success_details", count=len(image_files), path=path),
            )

        self.run_with_loading(
            self.t("images_to_pdf_button"),
            convert,
            conversion_complete,
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("images_to_pdf_fail", error=error),
            ),
        )
