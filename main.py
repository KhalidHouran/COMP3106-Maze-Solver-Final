"""Main entry point for the risk-aware maze-solving application."""

import tkinter as tk
from visualization import MazeApp


def main():
    root = tk.Tk()
    MazeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()