"""
Production Efficiency Calculator -- Version 2 (graphical window)
----------------------------------------------------------------
The same calculator as efficiency_calculator.py, but in a desktop window
built with tkinter, which comes with Python (nothing to install).

Run it with:  python efficiency_gui.py

All validation, math and number formatting is imported from
efficiency_calculator.py, so the two versions always give identical answers.
This file only builds the window.

New ideas used in this file (each is explained where it first appears):
  * widgets, grid() layout, StringVar, callbacks, mainloop()
  * class and self
  * lambda (a tiny unnamed function)
"""

import tkinter as tk
from tkinter import ttk  # 'ttk' = themed widgets that look like normal Windows controls

# Reuse the existing logic instead of writing it again
from efficiency_calculator import (
    FIELD_LABELS,
    RESULT_ROWS,
    InputError,
    compute_results,
    format_results,
    result_note,
)

FIELD_UNITS = {"current": "units/hr", "target": "units/hr", "hours": "hours"}

EMPTY_RESULT = "—"  # shown in the results area before anything is calculated
ERROR_COLOUR = "#b00020"  # dark red


class EfficiencyCalculatorApp:
    """Builds the window and responds to button clicks.

    A CLASS bundles together data (the boxes, the result labels) and the
    functions that work on that data (calculate, clear). Inside the class,
    'self' means "this particular window", so self.inputs is this window's
    own set of input boxes.
    """

    def __init__(self, root):
        # __init__ runs automatically when the app is created: it builds the window.
        self.root = root
        root.title("Production Efficiency Calculator")
        root.resizable(False, False)  # the window still grows by itself to fit its contents

        style = ttk.Style()
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Value.TLabel", font=("Segoe UI", 10, "bold"))
        style.configure("Error.TLabel", foreground=ERROR_COLOUR)

        # A WIDGET is any building block of a window: labels, boxes, buttons, frames.
        # A Frame is an invisible container that holds other widgets.
        main = ttk.Frame(root, padding=20)

        # grid() places widgets in rows and columns, like cells in a spreadsheet.
        # 'sticky="w"' pins a widget to the West (left) side of its cell;
        # "e" is East (right), and "ew" stretches it across the whole cell.
        main.grid(row=0, column=0)

        ttk.Label(main, text="Production Efficiency Calculator",
                  style="Title.TLabel").grid(row=0, column=0, pady=(0, 15))

        self._build_inputs(main)
        self._build_buttons(main)

        # A StringVar is a box holding text that is linked to a widget:
        # change the StringVar with .set() and the label on screen updates by itself.
        self.error_text = tk.StringVar()
        ttk.Label(main, textvariable=self.error_text, style="Error.TLabel",
                  wraplength=340).grid(row=3, column=0, sticky="w", pady=(10, 0))

        self._build_results(main)

        self.clear()  # start with everything empty and the cursor in the first box

    # ----- building the three sections ------------------------------------
    def _build_inputs(self, parent):
        frame = ttk.LabelFrame(parent, text="Inputs", padding=10)
        frame.grid(row=1, column=0, sticky="ew")

        self.inputs = {}   # field name -> StringVar holding what was typed
        self.entries = {}  # field name -> the Entry box itself (to move the cursor)

        for row, field in enumerate(["current", "target", "hours"]):
            # enumerate() gives a counter (0, 1, 2) alongside each item: used as the row number
            ttk.Label(frame, text=FIELD_LABELS[field] + ":").grid(
                row=row, column=0, sticky="w", pady=4)

            self.inputs[field] = tk.StringVar()
            entry = ttk.Entry(frame, textvariable=self.inputs[field], width=12,
                              justify="right")
            entry.grid(row=row, column=1, padx=8, pady=4)
            self.entries[field] = entry

            # Pressing Enter while typing in a box calculates.
            # "<KP_Enter>" is the Enter key on the number keypad (needed on Linux).
            entry.bind("<Return>", self.calculate)
            entry.bind("<KP_Enter>", self.calculate)

            ttk.Label(frame, text=FIELD_UNITS[field]).grid(
                row=row, column=2, sticky="w")

    def _build_buttons(self, parent):
        frame = ttk.Frame(parent)
        frame.grid(row=2, column=0, pady=(12, 0))

        # 'command=self.calculate' is a CALLBACK: we hand the button the function
        # itself (no brackets), and tkinter calls it later, when the button is clicked.
        self.calculate_button = ttk.Button(frame, text="Calculate", command=self.calculate)
        self.calculate_button.grid(row=0, column=0, padx=5)
        self.clear_button = ttk.Button(frame, text="Clear", command=self.clear)
        self.clear_button.grid(row=0, column=1, padx=5)

        # Buttons normally react to the Space bar only. These lines make Enter
        # press whichever button has keyboard focus (reached with the Tab key).
        # 'lambda event: ...' is a tiny one-line function; 'b=button' remembers
        # which button this particular line is for.
        for button in [self.calculate_button, self.clear_button]:
            button.bind("<Return>", lambda event, b=button: b.invoke())
            button.bind("<KP_Enter>", lambda event, b=button: b.invoke())

    def _build_results(self, parent):
        frame = ttk.LabelFrame(parent, text="Results", padding=10)
        frame.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        frame.columnconfigure(1, weight=1)  # let the value column take spare space

        self.results = {}       # result key -> StringVar with the text shown
        self.result_labels = {}  # result key -> the Label itself (used by the tests)
        for row, (key, label, unit) in enumerate(RESULT_ROWS):
            ttk.Label(frame, text=label + ":").grid(row=row, column=0, sticky="w", pady=2)
            self.results[key] = tk.StringVar()
            # width=-16 means "AT LEAST 16 characters wide": the label grows when a
            # long number needs more room, so no digits are ever cut off.
            value_label = ttk.Label(frame, textvariable=self.results[key],
                                    style="Value.TLabel", anchor="e", width=-16)
            value_label.grid(row=row, column=1, sticky="e", padx=(10, 0))
            self.result_labels[key] = value_label

        self.note_text = tk.StringVar()  # reduction / no-change note
        ttk.Label(frame, textvariable=self.note_text, wraplength=340).grid(
            row=len(RESULT_ROWS), column=0, columnspan=2, sticky="w", pady=(6, 0))

    # ----- button actions --------------------------------------------------
    def calculate(self, event=None):
        """Run when Calculate is clicked or Enter is pressed in a box.

        'event=None' is needed because a key press passes in an extra 'event'
        argument, while a button click passes nothing. We don't use it.
        """
        try:
            results = compute_results(
                self.inputs["current"].get(),  # .get() reads the text from a StringVar
                self.inputs["target"].get(),
                self.inputs["hours"].get(),
            )
        except InputError as error:
            self._clear_results()
            self.error_text.set("⚠ " + str(error))
            self.entries[error.field].focus_set()            # put the cursor in the bad box
            self.entries[error.field].select_range(0, "end")  # highlight its text
            return "break"  # tells tkinter the Enter key has been fully handled

        self.error_text.set("")
        texts = format_results(results)  # same formatting as the terminal version
        for key in texts:
            self.results[key].set(texts[key])
        self.note_text.set(result_note(results["improvement"]))
        return "break"

    def clear(self):
        """Empty the boxes, results and error, and return the cursor to the first box."""
        for variable in self.inputs.values():
            variable.set("")
        self._clear_results()
        self.error_text.set("")
        self.entries["current"].focus_set()

    def _clear_results(self):
        for variable in self.results.values():
            variable.set(EMPTY_RESULT)
        self.note_text.set("")


# ---------------------------------------------------------------------------
# Start the program
# ---------------------------------------------------------------------------
def main():
    root = tk.Tk()  # the main window
    EfficiencyCalculatorApp(root)
    # mainloop() keeps the window open, waiting for clicks and key presses,
    # until the window is closed. Code after this line runs only after closing.
    root.mainloop()


if __name__ == "__main__":
    main()
