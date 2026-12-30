import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tkinterdnd2 import DND_FILES

from pdf_manager_service import is_pdf_file


class PreviewStandaloneMixin:
    """Standalone preview tab application behavior."""

    def build_preview_standalone_tab(self):
        """Build the standalone preview tab with file selection and preview.

        Crée l'onglet d'aperçu autonome avec sélection de fichier et prévisualisation.
        """
        self.preview_standalone_title_label = tk.Label(
            self.preview_standalone_tab,
            text=self.t("preview_title"),
            font=("Segoe UI", 11, "bold"),
            anchor="w",
            padx=15,
            pady=10,
        )
        self.preview_standalone_title_label.pack(fill="x")

        file_frame = tk.Frame(self.preview_standalone_tab, padx=15, pady=5)
        file_frame.pack(fill="x")

        self.preview_standalone_input_label = tk.Label(file_frame, text=self.t("pdf_file_label"), width=16, anchor="w")
        self.preview_standalone_input_label.pack(side="left")

        self.preview_standalone_source_var = tk.StringVar(value="")
        self.preview_standalone_source_entry = tk.Entry(
            file_frame, textvariable=self.preview_standalone_source_var, width=60
        )
        self.preview_standalone_source_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.preview_standalone_source_entry.drop_target_register(DND_FILES)
        self.preview_standalone_source_entry.dnd_bind("<<Drop>>", self.on_preview_standalone_drop)

        self.preview_standalone_browse_button = ttk.Button(
            file_frame,
            text=self.t("browse"),
            command=self.choose_preview_standalone_source,
        )
        self.preview_standalone_browse_button.pack(side="left")

        content_frame = tk.Frame(self.preview_standalone_tab, padx=15, pady=8)
        content_frame.pack(fill="both", expand=True)

        self.preview_standalone_nav = tk.Frame(content_frame)
        self.preview_standalone_nav.pack(fill="x", pady=6)

        self.preview_standalone_prev_button = tk.Button(
            self.preview_standalone_nav,
            text="←",
            width=5,
            command=self.preview_standalone_previous_page,
            state=tk.DISABLED,
        )
        self.preview_standalone_prev_button.pack(side="left")

        self.preview_standalone_page_var = tk.StringVar(value=self.t("page_label", current=1, total=1))
        self.preview_standalone_page_label = tk.Label(
            self.preview_standalone_nav, textvariable=self.preview_standalone_page_var, font=("Segoe UI", 9), anchor="center"
        )
        self.preview_standalone_page_label.pack(side="left", expand=True, fill="x")

        self.preview_standalone_next_button = tk.Button(
            self.preview_standalone_nav,
            text="→",
            width=5,
            command=self.preview_standalone_next_page,
            state=tk.DISABLED,
        )
        self.preview_standalone_next_button.pack(side="right")

        rotation_frame = tk.Frame(content_frame)
        rotation_frame.pack(fill="x", pady=(0, 6))

        self.preview_standalone_rotate_left_button = tk.Button(
            rotation_frame,
            text=self.t("rotate_left"),
            command=lambda: self.preview_standalone_rotate_current_page(-90),
            state=tk.DISABLED,
        )
        self.preview_standalone_rotate_left_button.pack(side="left", expand=True, fill="x", padx=(0, 3))

        self.preview_standalone_rotate_right_button = tk.Button(
            rotation_frame,
            text=self.t("rotate_right"),
            command=lambda: self.preview_standalone_rotate_current_page(90),
            state=tk.DISABLED,
        )
        self.preview_standalone_rotate_right_button.pack(side="left", expand=True, fill="x", padx=(3, 0))

        self.preview_standalone_save_rotated_button = tk.Button(
            content_frame,
            text=self.t("save_rotated"),
            command=self.preview_standalone_save_rotated_copy,
            state=tk.DISABLED,
        )
        self.preview_standalone_save_rotated_button.pack(fill="x", pady=(0, 6))

        self.preview_standalone_label = tk.Label(
            content_frame,
            text=self.t("no_pdf_selected_preview"),
            bg="#f5f5f5",
            relief="solid",
            bd=1,
            anchor="center",
            justify="center",
            compound="center",
            font=("Segoe UI", 9),
        )
        self.preview_standalone_label.pack(fill="both", expand=True)
        self.preview_standalone_label.image = None
        self.preview_standalone_temp_path = None
        self.preview_standalone_page_index = 0
        self.preview_standalone_rotations = {}

    def choose_preview_standalone_source(self):
        """Open a file dialog to select a PDF for preview.

        Ouvre une boîte de dialogue pour sélectionner un PDF à prévisualiser.
        """
        file_path = filedialog.askopenfilename(
            title=self.t("select_pdf"),
            filetypes=[(self.t("files_filter"), "*.pdf"), (self.t("all_files"), "*.*")],
        )
        if file_path and is_pdf_file(file_path):
            self.preview_standalone_source_var.set(file_path)
            self.preview_standalone_page_index = 0
            self.preview_standalone_rotations = {}
            self.preview_standalone_update_preview()
        elif file_path:
            messagebox.showerror(self.t("app_error"), self.t("select_pdf"))

    def on_preview_standalone_drop(self, event):
        """Handle dropped files in the preview standalone file entry.

        Gère les fichiers déposés dans le champ d'entrée de fichier autonome.
        """
        files = self.parse_drop_files(event.data)
        if files:
            for file_path in files:
                if is_pdf_file(file_path):
                    self.preview_standalone_source_var.set(file_path)
                    self.preview_standalone_page_index = 0
                    self.preview_standalone_rotations = {}
                    self.preview_standalone_update_preview()
                    return
            messagebox.showerror(self.t("app_error"), self.t("select_pdf"))

    def preview_standalone_next_page(self):
        """Go to the next page in the preview.

        Passe à la page suivante dans l'aperçu.
        """
        if not self.preview_standalone_source_var.get():
            return
        self.preview_standalone_page_index += 1
        self.preview_standalone_update_preview()

    def preview_standalone_previous_page(self):
        """Go to the previous page in the preview.

        Revient à la page précédente dans l'aperçu.
        """
        if not self.preview_standalone_source_var.get():
            return
        if self.preview_standalone_page_index <= 0:
            return
        self.preview_standalone_page_index -= 1
        self.preview_standalone_update_preview()

    def preview_standalone_rotate_current_page(self, degrees):
        """Rotate the page currently shown in the preview.

        Fait pivoter la page actuellement affichée dans l'aperçu.
        """
        pdf_path = self.preview_standalone_source_var.get()
        if not pdf_path:
            return

        page_rotation = (self.preview_standalone_rotations.get(self.preview_standalone_page_index, 0) + degrees) % 360
        if page_rotation:
            self.preview_standalone_rotations[self.preview_standalone_page_index] = page_rotation
        else:
            if self.preview_standalone_page_index in self.preview_standalone_rotations:
                del self.preview_standalone_rotations[self.preview_standalone_page_index]

        self.preview_standalone_refresh_rotation_controls()
        self.preview_standalone_update_preview()

    def preview_standalone_refresh_rotation_controls(self, has_page=True):
        """Enable rotation and save controls for the current file.

        Active les commandes de rotation et d'enregistrement pour le fichier actuel.
        """
        state = tk.NORMAL if self.preview_standalone_source_var.get() and has_page else tk.DISABLED
        self.preview_standalone_rotate_left_button.config(state=state)
        self.preview_standalone_rotate_right_button.config(state=state)
        has_rotations = bool(self.preview_standalone_rotations)
        self.preview_standalone_save_rotated_button.config(state=tk.NORMAL if has_rotations else tk.DISABLED)

    def preview_standalone_save_rotated_copy(self):
        """Save a separate copy of the PDF with preview rotations.

        Enregistre une copie séparée du PDF avec les rotations d'aperçu.
        """
        pdf_path = self.preview_standalone_source_var.get()
        if not pdf_path:
            return
        rotations = dict(self.preview_standalone_rotations)
        if not rotations:
            return

        base_name, extension = os.path.splitext(os.path.basename(pdf_path))
        output_path = filedialog.asksaveasfilename(
            title=self.t("save_rotated_dialog"),
            initialdir=os.path.dirname(pdf_path),
            initialfile=f"{base_name}_rotated{extension}",
            defaultextension=".pdf",
            filetypes=[(self.t("files_filter"), "*.pdf")],
        )
        if not output_path:
            return

        from pdf_manager_service import rotate_pdf_pages

        self.run_with_loading(
            self.t("save_rotated"),
            lambda: rotate_pdf_pages(pdf_path, output_path, rotations),
            lambda saved_path: messagebox.showinfo(
                self.t("rotated_success"),
                self.t("rotated_success_details", path=saved_path),
            ),
            lambda error: messagebox.showerror(
                self.t("app_error"),
                self.t("rotated_fail", error=error),
            ),
        )

    def preview_standalone_set_unavailable(self, pdf_path):
        """Mark the preview as unavailable.

        Marque l'aperçu comme indisponible.
        """
        self.preview_standalone_prev_button.config(state=tk.DISABLED)
        self.preview_standalone_next_button.config(state=tk.DISABLED)
        self.preview_standalone_refresh_rotation_controls(has_page=False)
        self.preview_standalone_label.config(
            text=self.t("preview_unavailable", name=os.path.basename(pdf_path)),
            image="",
        )
        self.preview_standalone_label.image = None
        if self.preview_standalone_temp_path and os.path.exists(self.preview_standalone_temp_path):
            os.remove(self.preview_standalone_temp_path)
        self.preview_standalone_temp_path = None

    def preview_standalone_display_preview(self, result, pdf_path):
        """Display the rendered preview thumbnail.

        Affiche la miniature d'aperçu rendue.
        """
        import tkinter as tk_module

        page_count, preview_path = result
        if page_count <= 0:
            self.preview_standalone_page_index = 0
            self.preview_standalone_page_var.set(self.t("page_label", current=1, total=1))
            self.preview_standalone_prev_button.config(state=tk.DISABLED)
            self.preview_standalone_next_button.config(state=tk.DISABLED)
            self.preview_standalone_refresh_rotation_controls(has_page=False)
            self.preview_standalone_set_unavailable(pdf_path)
            return

        if self.preview_standalone_page_index >= page_count:
            self.preview_standalone_page_index = page_count - 1

        self.preview_standalone_refresh_rotation_controls()
        self.preview_standalone_page_var.set(
            self.t("page_label", current=self.preview_standalone_page_index + 1, total=page_count)
        )
        self.preview_standalone_prev_button.config(
            state=tk.NORMAL if page_count > 1 and self.preview_standalone_page_index > 0 else tk.DISABLED
        )
        self.preview_standalone_next_button.config(
            state=tk.NORMAL if page_count > 1 and self.preview_standalone_page_index < page_count - 1 else tk.DISABLED
        )

        if not preview_path:
            self.preview_standalone_set_unavailable(pdf_path)
            return

        old_preview_path = self.preview_standalone_temp_path
        try:
            photo = tk_module.PhotoImage(file=preview_path)
            max_width = 400
            max_height = 500
            width = photo.width()
            height = photo.height()
            scale = max(1, int(max(width / max_width, height / max_height)))
            if scale > 1:
                photo = photo.subsample(scale)
            self.preview_standalone_label.config(text="", image=photo, compound="center")
            self.preview_standalone_label.image = photo
            self.preview_standalone_temp_path = preview_path
        except (OSError, tk_module.TclError):
            self.preview_standalone_set_unavailable(pdf_path)
            if os.path.exists(preview_path):
                os.remove(preview_path)
            self.preview_standalone_temp_path = None

        if old_preview_path and os.path.exists(old_preview_path):
            os.remove(old_preview_path)

    def preview_standalone_render_thumbnail(self, pdf_path, page_number=0):
        """Render a PDF thumbnail in a worker thread.

        Rend une miniature PDF dans un thread de travail.
        """
        import pymupdf
        import tempfile

        with pymupdf.open(pdf_path) as document:
            page_count = document.page_count
            if page_count == 0:
                return page_count, None
            page_index = max(0, min(int(page_number), page_count - 1))
            page = document[page_index]
            page_rotation = self.preview_standalone_rotations.get(page_index, 0)
            page.set_rotation((page.rotation + page_rotation) % 360)
            pix = page.get_pixmap(matrix=pymupdf.Matrix(1.8, 1.8), alpha=False)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_file:
            temp_path = temp_file.name
        try:
            pix.save(temp_path)
        except Exception:
            os.remove(temp_path)
            raise
        return page_count, temp_path

    def preview_standalone_update_preview(self):
        """Refresh the preview image, page number, and navigation controls.

        Actualise l'image, le numéro de page et les commandes de navigation.
        """
        pdf_path = self.preview_standalone_source_var.get()
        if not pdf_path or not os.path.isfile(pdf_path):
            if self.preview_standalone_temp_path and os.path.exists(self.preview_standalone_temp_path):
                os.remove(self.preview_standalone_temp_path)
            self.preview_standalone_temp_path = None
            self.preview_standalone_page_index = 0
            self.preview_standalone_page_var.set(self.t("page_label", current=1, total=1))
            self.preview_standalone_prev_button.config(state=tk.DISABLED)
            self.preview_standalone_next_button.config(state=tk.DISABLED)
            self.preview_standalone_refresh_rotation_controls(has_page=False)
            self.preview_standalone_label.config(text=self.t("no_pdf_selected_preview"), image="")
            self.preview_standalone_label.image = None
            return

        page_index = self.preview_standalone_page_index
        self.preview_standalone_label.config(
            text=self.t("loading_message", action=self.t("preview_title")), image=""
        )
        self.preview_standalone_label.image = None

        self.run_with_loading(
            self.t("preview_title"),
            lambda: self.preview_standalone_render_thumbnail(pdf_path, page_index),
            lambda result: self.preview_standalone_display_preview(result, pdf_path),
            lambda _error: self.preview_standalone_set_unavailable(pdf_path),
        )
