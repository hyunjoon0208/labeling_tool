# Bounding Box Labeler

A simple Python GUI tool for creating bounding box annotations from `jpg`, `jpeg`, and `png` images.

This tool opens every image in a selected directory one by one.  
For each image, you can click the top-left and bottom-right corners of objects to create bounding boxes.  
The annotations are saved as `.txt` files with the same base filename as the image.

## Features

- Supports `jpg`, `jpeg`, and `png` images
- GUI-based annotation using mouse clicks
- Multiple bounding boxes per image
- Automatically moves through all images in a directory
- Saves annotations as plain `.txt` files
- Coordinates are saved using the original image resolution
- Simple keyboard shortcuts

## Environment

Tested environment:

- Windows 11
- Python 3.9 or later

The program should also work on other operating systems that support Python, Tkinter, and Pillow.

## Installation

Clone this repository:

```bash
git clone https://github.com/YOUR_USERNAME/bbox-labeler.git
cd bbox-labeler
```

Install dependencies:

```bash
pip install -r requirements.txt
```

> Note: `tkinter` is usually included with the standard Python installation on Windows.

## Usage

Run the program:

```bash
python bbox_labeler.py
```

After running the program:

1. Select the folder containing your images.
2. Select the folder where annotation `.txt` files will be saved.
3. Annotate each image using mouse clicks and keyboard shortcuts.

## Controls

| Action | Control |
|---|---|
| Select first corner | Left mouse click |
| Select second corner | Left mouse click |
| Save current image and move to next image | `N` |
| Undo last bounding box | `U` |
| Save current image and quit | `Q` |

## Annotation Format

For each image, the program creates a `.txt` file with the same filename.

Example:

```text
image_001.jpg
image_001.txt
```

Each line in the `.txt` file represents one bounding box:

```text
x1 y1 x2 y2
```

Where:

- `x1`: top-left x coordinate
- `y1`: top-left y coordinate
- `x2`: bottom-right x coordinate
- `y2`: bottom-right y coordinate

Example:

```text
120 55 430 310
500 200 760 480
```

## Example Directory Structure

```text
bbox-labeler/
├── bbox_labeler.py
├── requirements.txt
├── README.md
└── .gitignore
```

Example dataset structure:

```text
dataset/
├── images/
│   ├── image_001.jpg
│   ├── image_002.png
│   └── image_003.jpg
└── labels/
    ├── image_001.txt
    ├── image_002.txt
    └── image_003.txt
```

## Notes

- If you press `N` without drawing any bounding box, an empty `.txt` file will still be created.
- If the image is too large, it will be resized for display only.
- Saved coordinates always correspond to the original image size, not the resized GUI display.
- The current annotation format does not include class labels. It only stores bounding box coordinates.

## License

This project is released under the MIT License.
