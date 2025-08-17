import json
import tkinter as tk
from tkinter import filedialog, messagebox

def load_json_with_lines(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    text = "".join(lines)
    data = json.loads(text)

    def extract_key_lines(obj, parent_key="", line_idx=0):
        key_lines = {}
        i = line_idx
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith('"') and ":" in line:
                key = line.split(":", 1)[0].strip().strip('"')
                full_key = f"{parent_key}.{key}" if parent_key else key
                key_lines[full_key] = i + 1
                if "{" in line and not line.endswith("{}") and not line.endswith("},"):
                    nested, i = extract_key_lines(obj.get(key, {}), full_key, i + 1)
                    key_lines.update(nested)
            if "}" in line:
                return key_lines, i
            i += 1
        return key_lines, i

    key_lines, _ = extract_key_lines(data, "")
    return data, key_lines


def flatten_keys(d, parent_key=""):
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}.{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_keys(v, new_key))
        else:
            items.append(new_key)
    return items


def compare_json():
    base_file = filedialog.askopenfilename(title="Select Base JSON", filetypes=[("JSON files", "*.json")])
    if not base_file:
        return

    trans_file = filedialog.askopenfilename(title="Select Translation JSON", filetypes=[("JSON files", "*.json")])
    if not trans_file:
        return

    try:
        base_data, base_lines = load_json_with_lines(base_file)
        trans_data, _ = load_json_with_lines(trans_file)
        missing = set(flatten_keys(base_data)) - set(flatten_keys(trans_data))

        text_keys.delete("1.0", tk.END)
        text_lines.delete("1.0", tk.END)

        if not missing:
            text_keys.insert(tk.END, "No missing keys!\n")
        else:
            text_keys.insert(tk.END, f"Missing keys in {trans_file}:\n\n")
            text_lines.insert(tk.END, f"\n\n")      
            for key in sorted(missing, key=lambda k: base_lines[k]):
                line_number = base_lines.get(key, "?")
                text_keys.insert(tk.END, f"{key}\n")
                text_lines.insert(tk.END, f"{line_number}\n")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to compare Json files: {e}")


root = tk.Tk()
root.title("New Json Key Detector")

frame = tk.Frame(root)
frame.pack(padx=10, pady=10)

btn = tk.Button(frame, text="Compare Json Files", command=compare_json)
btn.pack(pady=5)

container = tk.Frame(frame)
container.pack()

scrollbar = tk.Scrollbar(container)
scrollbar.pack(side="right", fill="y")

text_keys = tk.Text(container, width=70, height=25, yscrollcommand=scrollbar.set)
text_keys.pack(side="left", padx=(0, 5))

text_lines = tk.Text(container, width=10, height=25, yscrollcommand=scrollbar.set)
text_lines.pack(side="left")

def yview(*args):
    text_keys.yview(*args)
    text_lines.yview(*args)

scrollbar.config(command=yview)

def on_mousewheel(event):
    text_keys.yview_scroll(int(-1*(event.delta/120)), "units")
    text_lines.yview_scroll(int(-1*(event.delta/120)), "units")
    return "break"

text_keys.bind("<MouseWheel>", on_mousewheel)
text_lines.bind("<MouseWheel>", on_mousewheel)

root.mainloop()
