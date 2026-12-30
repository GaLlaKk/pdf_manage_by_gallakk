import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinterdnd2 import DND_FILES

from pdf_manager_service import add_watermark_to_pdf, is_pdf_file


class WatermarkTabMixin:
    """Watermark tab application behavior."""

    def build_watermark_tab(self):
        """Build the watermark tab controls and options.

        Crée l'onglet de filigrane et ses options.
        """
        self.watermark_title_label = tk.Label(
            self.watermark_tab,
            text=self.t("watermark_title"),
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=15,
            pady=12,
        )
        self.watermark_title_label.pack(fill="x")

        input_frame = tk.Frame(self.watermark_tab, padx=15, pady=5)
        input_frame.pack(fill="x")
        self.watermark_input_label = tk.Label(input_frame, text=self.t("watermark_input_label"), width=16, anchor="w")
        self.watermark_input_label.pack(side="left")
        self.watermark_source_entry = tk.Entry(input_frame, textvariable=self.watermark_source_var, width=60)
        self.watermark_source_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.watermark_choose_file_button = ttk.Button(
            input_frame,
            text=self.t("browse"),
            command=self.choose_watermark_source,
        )
        self.watermark_choose_file_button.pack(side="left")
        
        # Enable drag and drop for watermark source
        self.watermark_source_entry.drop_target_register(DND_FILES)
        self.watermark_source_entry.dnd_bind("<<Drop>>", self.on_watermark_source_drop)

        watermark_text_frame = tk.Frame(self.watermark_tab, padx=15, pady=5)
        watermark_text_frame.pack(fill="x")
        self.watermark_text_label = tk.Label(watermark_text_frame, text=self.t("watermark_text_label"), width=16, anchor="w")
        self.watermark_text_label.pack(side="left")
        self.watermark_text_entry = tk.Entry(watermark_text_frame, textvariable=self.watermark_text_var, width=60)
        self.watermark_text_entry.pack(side="left", fill="x", expand=True, padx=10)

        opacity_frame = tk.Frame(self.watermark_tab, padx=15, pady=5)
        opacity_frame.pack(fill="x")
        self.watermark_opacity_label = tk.Label(opacity_frame, text=self.t("watermark_opacity_label"), width=16, anchor="w")
        self.watermark_opacity_label.pack(side="left")
        self.watermark_opacity_scale = ttk.Scale(
            opacity_frame,
            from_=0.1,
            to=1.0,
            variable=self.watermark_opacity_var,
            orient="horizontal",
        )
        self.watermark_opacity_scale.pack(side="left", fill="x", expand=True, padx=10)
        self.watermark_opacity_value_label = tk.Label(opacity_frame, text="1.0", width=5, anchor="center")
        self.watermark_opacity_value_label.pack(side="left", padx=5)
        self.watermark_opacity_var.trace("w", self.update_watermark_opacity_display)

        pages_frame = tk.Frame(self.watermark_tab, padx=15, pady=10)
        pages_frame.pack(fill="x")
        self.watermark_pages_label = tk.Label(
            pages_frame,
            text=self.t("watermark_pages_label"),
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        self.watermark_pages_label.pack(anchor="w")
        self.watermark_all_pages_radio = tk.Radiobutton(
            pages_frame,
            text=self.t("watermark_all_pages"),
            variable=self.watermark_pages_mode_var,
            value="all",
        )
        self.watermark_all_pages_radio.pack(anchor="w", pady=2)
        self.watermark_custom_pages_radio = tk.Radiobutton(
            pages_frame,
            text=self.t("watermark_custom_pages"),
            variable=self.watermark_pages_mode_var,
            value="custom",
        )
        self.watermark_custom_pages_radio.pack(anchor="w", pady=2)

        custom_pages_input_frame = tk.Frame(self.watermark_tab, padx=35, pady=5)
        custom_pages_input_frame.pack(fill="x")
        self.watermark_pages_entry = tk.Entry(custom_pages_input_frame, textvariable=self.watermark_pages_var, width=60)
        self.watermark_pages_entry.pack(side="left", fill="x", expand=True)
        self.watermark_pages_hint_label = tk.Label(
            self.watermark_tab,
            text=self.t("watermark_pages_hint"),
            fg="#666666",
            padx=35,
            pady=2,
        )
        self.watermark_pages_hint_label.pack(anchor="w")

        output_frame = tk.Frame(self.watermark_tab, padx=15, pady=5)
        output_frame.pack(fill="x")
        self.watermark_output_label = tk.Label(output_frame, text=self.t("watermark_output_label"), width=16, anchor="w")
        self.watermark_output_label.pack(side="left")
        self.watermark_output_entry = tk.Entry(output_frame, textvariable=self.watermark_output_var, width=60)
        self.watermark_output_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.watermark_choose_output_button = ttk.Button(
            output_frame,
            text=self.t("choose"),
            command=self.choose_watermark_output,
        )
        self.watermark_choose_output_button.pack(side="left")

        buttons_frame = tk.Frame(self.watermark_tab, padx=15, pady=10)
        buttons_frame.pack(fill="x")
        self.watermark_button = tk.Button(
            buttons_frame,
            text=self.t("watermark_button"),
            command=self.add_watermark_to_pdf_selected,
            width=18,
        )
        self.watermark_button.pack(side="right")

    def update_watermark_opacity_display(self, *args):
        """Update the opacity display label when the scale changes."""
        value = float(self.watermark_opacity_var.get())
        self.watermark_opacity_value_label.config(text=f"{value:.2f}")

    def choose_watermark_source(self):
        """Select the PDF to watermark and suggest a separate output path.

        Sélectionne le PDF à filigrane et propose un chemin de sortie distinct.
        """
        file_path = filedialog.askopenfilename(
            title=self.t("watermark_choose_file"),
            filetypes=[(self.t("files_filter"), "*.pdf"), (self.t("all_files"), "*.*")],
        )
        if file_path:
            def source_loaded(_page_count):
                self.watermark_source_var.set(file_path)
                base_name, extension = os.path.splitext(file_path)
                self.watermark_output_var.set(f"{base_name}_watermarked{extension}")

            self.run_with_loading(
                self.t("watermark_button"),
                lambda: self.read_pdf_page_count(file_path),
                source_loaded,
                lambda error: messagebox.showerror(
                    self.t("app_error"),
                    self.t("watermark_fail", error=error),
                ),
            )

    def on_watermark_source_drop(self, event):
        """Handle dropped files on watermark source entry.
        
        Traite les fichiers déposés sur le champ source du filigrane.
        """
        paths = event.data.strip('{}').split(' ')
        dropped_file = paths[0]
        
        if not is_pdf_file(dropped_file):
            messagebox.showwarning(
                self.t("invalid_file"),
                self.t("select_pdf"),
            )
            return
        
        def source_loaded(_page_count):
            self.watermark_source_var.set(dropped_file)
            base_name, extension = os.path.splitext(dropped_file)
            self.watermark_output_var.set(f"{base_name}_watermarked{extension}")

        self.run_with_loading(
            self.t("watermark_button"),
            lambda: self.read_pdf_page_count(dropped_file),
            source_loaded,
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("watermark_fail", error=error),
            ),
        )

    def choose_watermark_output(self):
        """Choose where to save the watermarked PDF.

        Choisit l'emplacement d'enregistrement du PDF filigrane.
        """
        source_path = self.watermark_source_var.get().strip()
        initial_dir = os.path.dirname(source_path) if source_path else os.getcwd()
        default_name = os.path.basename(self.watermark_output_var.get().strip()) or "watermarked.pdf"
        output_path = filedialog.asksaveasfilename(
            title=self.t("watermark_save_pdf"),
            initialdir=initial_dir,
            initialfile=default_name,
            defaultextension=".pdf",
            filetypes=[(self.t("files_filter"), "*.pdf")],
        )
        if output_path:
            self.watermark_output_var.set(output_path)

    def add_watermark_to_pdf_selected(self):
        """Add watermark to the selected PDF and report success or errors.

        Ajoute le filigrane au PDF sélectionné et affiche le résultat.
        """
        source_path = self.watermark_source_var.get().strip()
        if not source_path:
            messagebox.showwarning(self.t("no_selection"), self.t("watermark_select_pdf"))
            return
        if not source_path.lower().endswith(".pdf") or not os.path.isfile(source_path):
            messagebox.showerror(self.t("invalid_pdf"), self.t("not_a_pdf"))
            return

        watermark_text = self.watermark_text_var.get().strip()
        if not watermark_text:
            messagebox.showwarning(self.t("no_selection"), self.t("watermark_text_required"))
            return

        output_path = self.watermark_output_var.get().strip()
        if not output_path:
            base_name, extension = os.path.splitext(source_path)
            output_path = f"{base_name}_watermarked{extension}"
            self.watermark_output_var.set(output_path)

        opacity = float(self.watermark_opacity_var.get())
        pages_mode = self.watermark_pages_mode_var.get()
        page_selection = None if pages_mode == "all" else self.watermark_pages_var.get().strip()

        def add_watermark():
            add_watermark_to_pdf(source_path, output_path, watermark_text, opacity=opacity, page_selection=page_selection)
            return output_path

        def watermark_complete(result):
            messagebox.showinfo(
                self.t("watermark_success"),
                self.t("watermark_success_details", path=result),
            )

        self.run_with_loading(
            self.t("watermark_button"),
            add_watermark,
            watermark_complete,
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("watermark_fail", error=error),
            ),
        )
