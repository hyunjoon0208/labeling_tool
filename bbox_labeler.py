import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk


class BoundingBoxLabeler:
    """
    Simple GUI bounding box annotation tool.

    Controls
    --------
    Left click twice : create one bounding box
    N                : save current labels and move to next image
    U                : undo last bounding box
    Q                : save current labels and quit
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Bounding Box Labeler")

        self.image_dir = None
        self.output_dir = None
        self.image_paths = []
        self.current_index = 0

        self.original_image = None
        self.display_image = None
        self.tk_image = None

        self.scale = 1.0
        self.click_points = []
        self.boxes = []

        # Maximum display size.
        # Original image coordinates are preserved when saving.
        self.max_display_width = 1200
        self.max_display_height = 800

        self.canvas = tk.Canvas(root, bg="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.info_label = tk.Label(
            root,
            text="N: Save & Next | U: Undo | Q: Save & Quit",
            anchor="w"
        )
        self.info_label.pack(fill=tk.X)

        self.canvas.bind("<Button-1>", self.on_mouse_click)
        self.root.bind("<n>", self.next_image)
        self.root.bind("<N>", self.next_image)
        self.root.bind("<u>", self.undo_box)
        self.root.bind("<U>", self.undo_box)
        self.root.bind("<q>", self.quit_program)
        self.root.bind("<Q>", self.quit_program)

        self.select_directories()
        self.load_image()

    def select_directories(self):
        self.image_dir = filedialog.askdirectory(title="Select image folder")
        if not self.image_dir:
            self.root.destroy()
            return

        self.output_dir = filedialog.askdirectory(title="Select label output folder")
        if not self.output_dir:
            self.root.destroy()
            return

        self.image_dir = Path(self.image_dir)
        self.output_dir = Path(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        extensions = ["*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG"]
        for ext in extensions:
            self.image_paths.extend(self.image_dir.glob(ext))

        self.image_paths = sorted(self.image_paths)

        if not self.image_paths:
            messagebox.showerror("Error", "No jpg, jpeg, or png images found.")
            self.root.destroy()

    def load_image(self):
        if self.current_index >= len(self.image_paths):
            messagebox.showinfo("Done", "All images have been annotated.")
            self.root.destroy()
            return

        image_path = self.image_paths[self.current_index]

        self.original_image = Image.open(image_path).convert("RGB")
        original_w, original_h = self.original_image.size

        scale_w = self.max_display_width / original_w
        scale_h = self.max_display_height / original_h
        self.scale = min(scale_w, scale_h, 1.0)

        display_w = int(original_w * self.scale)
        display_h = int(original_h * self.scale)

        self.display_image = self.original_image.resize(
            (display_w, display_h),
            Image.Resampling.LANCZOS
        )
        self.tk_image = ImageTk.PhotoImage(self.display_image)

        self.canvas.delete("all")
        self.canvas.config(width=display_w, height=display_h)

        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_image)

        self.click_points = []
        self.boxes = []

        self.update_info()

    def update_info(self):
        image_path = self.image_paths[self.current_index]
        text = (
            f"[{self.current_index + 1}/{len(self.image_paths)}] "
            f"{image_path.name} | "
            f"Boxes: {len(self.boxes)} | "
            f"N: Save & Next | U: Undo | Q: Save & Quit"
        )
        self.info_label.config(text=text)

    def on_mouse_click(self, event):
        x, y = event.x, event.y

        display_w = self.display_image.width
        display_h = self.display_image.height

        if x < 0 or y < 0 or x >= display_w or y >= display_h:
            return

        self.click_points.append((x, y))

        radius = 4
        self.canvas.create_oval(
            x - radius, y - radius,
            x + radius, y + radius,
            fill="red",
            outline="red",
            tags="temp_point"
        )

        if len(self.click_points) == 2:
            x1, y1 = self.click_points[0]
            x2, y2 = self.click_points[1]

            left = min(x1, x2)
            top = min(y1, y2)
            right = max(x1, x2)
            bottom = max(y1, y2)

            original_box = self.display_to_original_box(left, top, right, bottom)
            self.boxes.append(original_box)

            self.canvas.delete("temp_point")
            self.draw_all_boxes()

            self.click_points = []
            self.update_info()

    def display_to_original_box(self, left, top, right, bottom):
        x1 = int(round(left / self.scale))
        y1 = int(round(top / self.scale))
        x2 = int(round(right / self.scale))
        y2 = int(round(bottom / self.scale))

        original_w, original_h = self.original_image.size

        x1 = max(0, min(x1, original_w - 1))
        y1 = max(0, min(y1, original_h - 1))
        x2 = max(0, min(x2, original_w - 1))
        y2 = max(0, min(y2, original_h - 1))

        return x1, y1, x2, y2

    def original_to_display_box(self, x1, y1, x2, y2):
        return (
            int(round(x1 * self.scale)),
            int(round(y1 * self.scale)),
            int(round(x2 * self.scale)),
            int(round(y2 * self.scale)),
        )

    def draw_all_boxes(self):
        self.canvas.delete("bbox")

        for idx, box in enumerate(self.boxes, start=1):
            x1, y1, x2, y2 = self.original_to_display_box(*box)

            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline="red",
                width=2,
                tags="bbox"
            )

            self.canvas.create_text(
                x1 + 5,
                y1 + 10,
                text=str(idx),
                fill="red",
                anchor=tk.W,
                tags="bbox"
            )

    def save_current_labels(self):
        if self.current_index >= len(self.image_paths):
            return

        image_path = self.image_paths[self.current_index]
        txt_path = self.output_dir / f"{image_path.stem}.txt"

        with open(txt_path, "w", encoding="utf-8") as f:
            for box in self.boxes:
                x1, y1, x2, y2 = box
                f.write(f"{x1} {y1} {x2} {y2}\n")

    def next_image(self, event=None):
        self.save_current_labels()
        self.current_index += 1
        self.load_image()

    def undo_box(self, event=None):
        if self.boxes:
            self.boxes.pop()
            self.draw_all_boxes()
            self.update_info()
        else:
            self.click_points = []
            self.canvas.delete("temp_point")

    def quit_program(self, event=None):
        self.save_current_labels()
        self.root.destroy()


def main():
    root = tk.Tk()
    BoundingBoxLabeler(root)
    root.mainloop()


if __name__ == "__main__":
    main()
