import tkinter as tk
from tkinter import ttk

# Mockup for camera parameters and their initial values
PARAMS = {
    'focus_absolute': 50,
    'exposure_time_absolute': 100,
    'sharpness': 75,
    'white_balance_temperature': 3000,
    'gain': 1.5,
    'saturation': 50,
    'contrast': 0,
    'brightness': 50
}

class CameraApp:
    def __init__(self, root, camera = None):
        self.root = root
        # self.camera = camera
        self.root.title("Camera Parameters Interface")
        self.root.resizable(False, False)
        self.create_widgets()

    def create_widgets(self):
        # Listbox to display parameters and values
        self.param_listbox = tk.Listbox(self.root, selectmode=tk.SINGLE, width=30, height=15)
        self.param_listbox.grid(row=0, column=0, columnspan=2, padx=10, pady=10)

        # Populate the Listbox with parameters and values
        self.update_listbox_params()

        # Label to display selected parameter name
        self.label = ttk.Label(self.root, text="Parameter:", width=35)
        self.label.grid(row=1, column=0, padx=10, pady=10)

        # Entry widget to input parameter value
        self.entry = ttk.Entry(self.root, width=5)
        self.entry.grid(row=1, column=1, padx=10, pady=10,sticky='ew')

        # Button to apply changes
        self.apply_button = ttk.Button(self.root, text="Apply", command=self.apply_changes)
        self.apply_button.grid(row=2, column=0, columnspan=2, pady=10)

        # Event binding for Listbox selection
        self.param_listbox.bind("<<ListboxSelect>>", self.update_label_and_entry)
    
    def apply_changes(self):
        # Get the selected parameter and its value
        selected_param = self.param_listbox.get(tk.ACTIVE)
        param, _ = selected_param.split(": ")
        new_param_value = int(self.entry.get())
        print(f"Setting {param} to {new_param_value}")
        # self.camera.update_param_value(param, new_param_value)
        PARAMS[param] = new_param_value
        self.update_listbox_params()

    def update_label_and_entry(self, event):
        # Update the label and entry when a new parameter is selected from the Listbox
        selected_param = self.param_listbox.get(tk.ACTIVE)
        param_name, param_value = selected_param.split(": ")
        self.label["text"] = f"Parameter: {param_name}"
        self.entry.delete(0, tk.END)
        self.entry.insert(0, param_value)
    
    def clear_listbox(self):
        # Clear all items from the Listbox
        self.param_listbox.delete(0, tk.END)

    def update_listbox_params(self):
        self.clear_listbox()
        for param, value in PARAMS.items():
            # value = vars(self.camera.config)[param]
            self.param_listbox.insert(tk.END, f"{param}: {value}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CameraApp(root)
    root.mainloop()
