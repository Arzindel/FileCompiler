import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font
from datetime import datetime

EXCLUDED_NAMES = ["prompt.txt"]
EXCLUDED_PREFIXES = ["file_list", "key", "api_key"]
EXCLUDED_DIRS = [".git", "venv"]

def should_exclude_file(filename):
    name = filename.lower()
    return (
        name in EXCLUDED_NAMES or
        any(name.startswith(prefix) for prefix in EXCLUDED_PREFIXES)
    )

def should_exclude_dir(dir_name):
    return dir_name.lower() in EXCLUDED_DIRS

def detect_language(file_name):
    ext = os.path.splitext(file_name)[1].lower()
    return {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".json": "json",
        ".html": "html",
        ".css": "css",
        ".sh": "bash",
        ".bat": "bat",
        ".cmd": "bat",
        ".java": "java",
        ".c": "c",
        ".cpp": "cpp",
        ".md": "markdown",
        ".txt": ""
    }.get(ext, "")

class FileCompilerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File Compiler")
        self.root.configure(bg='#f0f0f0')
        
        # Configure styles
        self.setup_styles()
        
        self.path_var = tk.StringVar()
        self.export_path_var = tk.StringVar()
        self.tree_items = {}      # item_id -> full path
        self.check_states = {}    # full path -> True/False

        self.setup_ui()
    
    def setup_styles(self):
        """Configure modern styling for the application"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure button style
        self.style.configure('Modern.TButton', 
                           background='#4a90e2',
                           foreground='white',
                           borderwidth=0,
                           focuscolor='none',
                           font=('Segoe UI', 9, 'bold'))
        self.style.map('Modern.TButton',
                      background=[('active', '#357abd')])
        
        # Configure frame style
        self.style.configure('Modern.TFrame', 
                           background='#ffffff',
                           relief='raised',
                           borderwidth=1)
        
        # Configure label style
        self.style.configure('Modern.TLabel',
                           background='#f0f0f0',
                           font=('Segoe UI', 10))
        
        # Configure treeview style
        self.style.configure('Modern.Treeview',
                           background='#ffffff',
                           foreground='#333333',
                           fieldbackground='#ffffff',
                           borderwidth=1,
                           font=('Consolas', 9))
        self.style.configure('Modern.Treeview.Heading',
                           background='#e8e8e8',
                           foreground='#333333',
                           font=('Segoe UI', 10, 'bold'))

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="15", style='Modern.TFrame')
        main_frame.pack(fill="both", expand=True)

        # Title
        title_label = tk.Label(main_frame, text="📁 File Compiler", 
                              font=('Segoe UI', 16, 'bold'),
                              bg='#ffffff', fg='#2c3e50')
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 15))

        # Input section with better spacing
        input_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        input_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)

        ttk.Label(input_frame, text="📂 Project Folder:", style='Modern.TLabel').grid(row=0, column=0, sticky="w", padx=(0, 10))
        path_entry = ttk.Entry(input_frame, textvariable=self.path_var, width=60, font=('Segoe UI', 10))
        path_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        ttk.Button(input_frame, text="Browse", command=self.browse_folder, style='Modern.TButton').grid(row=0, column=2, padx=(0, 5))
        ttk.Button(input_frame, text="📋 Fetch Files", command=self.fetch_files, style='Modern.TButton').grid(row=0, column=3)

        ttk.Label(input_frame, text="💾 Export To:", style='Modern.TLabel').grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(10, 0))
        export_entry = ttk.Entry(input_frame, textvariable=self.export_path_var, width=60, font=('Segoe UI', 10))
        export_entry.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(10, 0))
        ttk.Button(input_frame, text="Browse", command=self.browse_export_folder, style='Modern.TButton').grid(row=1, column=2, pady=(10, 0))

        # Treeview with modern styling
        tree_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        tree_frame.grid(row=2, column=0, columnspan=4, sticky="nsew", pady=10)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_frame, selectmode="none", style='Modern.Treeview')
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<Button-1>", self.toggle_checkbox)
        # Remove the forced open behavior - allow folders to be collapsible
        # self.tree.bind("<<TreeviewClose>>", lambda e: self.force_all_open())

        self.tree.column("#0", anchor="w", width=300)
        self.tree.heading("#0", text="📂 Files and Folders", anchor="w")
        
        main_frame.rowconfigure(2, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # Modern scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        vsb.grid(row=0, column=1, sticky='ns')
        self.tree.configure(yscrollcommand=vsb.set)

        # Modern button frame with better styling
        button_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        button_frame.grid(row=3, column=0, columnspan=4, pady=15)
        
        ttk.Button(button_frame, text="✅ Select All", command=self.select_all, style='Modern.TButton').pack(side="left", padx=8)
        ttk.Button(button_frame, text="❌ Deselect All", command=self.deselect_all, style='Modern.TButton').pack(side="left", padx=8)
        ttk.Button(button_frame, text="📤 Export", command=self.export_file, style='Modern.TButton').pack(side="left", padx=8)

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.path_var.set(folder)

    def browse_export_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.export_path_var.set(folder)

    def fetch_files(self):
        self.tree.delete(*self.tree.get_children())
        self.tree_items.clear()
        self.check_states.clear()

        folder = self.path_var.get()
        if not os.path.isdir(folder):
            messagebox.showerror("Error", "Invalid project folder path.")
            return

        self.export_path_var.set(folder)

        def add_to_tree(path, parent=""):
            for item in sorted(os.listdir(path)):
                full_path = os.path.join(path, item)
                if os.path.isdir(full_path) and should_exclude_dir(item):
                    continue
                if os.path.isfile(full_path) and should_exclude_file(item):
                    continue

                # Add appropriate icons for folders and files
                if os.path.isdir(full_path):
                    icon = "📁"
                    text = f"{icon} {item}"
                    # Start with folders collapsed (open=False)
                    item_id = self.tree.insert(parent, "end", text=text, open=False)
                else:
                    # Add file type icons
                    ext = os.path.splitext(item)[1].lower()
                    icon = self.get_file_icon(ext)
                    text = f"[✓] {icon} {item}"
                    item_id = self.tree.insert(parent, "end", text=text)
                
                self.tree_items[item_id] = full_path
                self.check_states[full_path] = True

                if os.path.isdir(full_path):
                    add_to_tree(full_path, item_id)
                    # Don't force folders open - let user control them

        add_to_tree(folder)
        # Remove the forced open call to allow collapsible folders
        # self.force_all_open()
    
    def get_file_icon(self, ext):
        """Return appropriate icon for file type"""
        icon_map = {
            '.py': '🐍',
            '.js': '📜',
            '.ts': '📘',
            '.json': '📋',
            '.html': '🌐',
            '.css': '🎨',
            '.sh': '⚡',
            '.bat': '⚙️',
            '.cmd': '⚙️',
            '.java': '☕',
            '.c': '⚡',
            '.cpp': '⚡',
            '.md': '📝',
            '.txt': '📄',
            '.yml': '📄',
            '.yaml': '📄',
            '.xml': '📄',
            '.csv': '📊',
            '.sql': '🗃️',
            '.gitignore': '🚫',
            '.env': '🔐',
            '.config': '⚙️',
            '.lock': '🔒',
            '.log': '📋',
            '.tmp': '🗑️',
            '.cache': '🗑️'
        }
        return icon_map.get(ext, '📄')

    def force_all_open(self):
        # This method is no longer needed since we want collapsible folders
        pass

    def expand_all(self, item_id):
        # This method is no longer needed since we want collapsible folders
        pass

    def toggle_checkbox(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "tree":
            return

        item_id = self.tree.identify_row(event.y)
        if not item_id:
            return

        full_path = self.tree_items.get(item_id)
        if full_path is None:
            return

        # Check if it's a directory (starts with 📁) - don't toggle checkboxes for folders
        text = self.tree.item(item_id, "text")
        if text.startswith("📁"):
            return

        current = self.check_states.get(full_path, False)
        new_state = not current
        self.check_states[full_path] = new_state

        def update_tree_label(item_id, state):
            text = self.tree.item(item_id, "text")
            # Extract the icon and name from the current text
            if text.startswith("[✓] ") or text.startswith("[ ] ") or text.startswith("[~] "):
                parts = text.split(" ", 2)
                if len(parts) >= 3:
                    icon = parts[1] if parts[1].startswith('📄') or parts[1].startswith('🐍') or parts[1].startswith('📜') else ''
                    name = parts[2] if len(parts) > 2 else ''
                else:
                    icon = ''
                    name = text[4:]
            else:
                icon = ''
                name = text
            
            symbol = "[✓] " if state else "[ ] "
            self.tree.item(item_id, text=f"{symbol}{icon} {name}" if icon else f"{symbol}{name}")

        def update_children(item_id, state):
            for child_id in self.tree.get_children(item_id):
                path = self.tree_items.get(child_id)
                if path:
                    self.check_states[path] = state
                    update_tree_label(child_id, state)
                update_children(child_id, state)

        def update_parents(item_id):
            parent_id = self.tree.parent(item_id)
            if not parent_id:
                return

            all_children = self.tree.get_children(parent_id)
            checked = 0
            total = 0

            for child in all_children:
                path = self.tree_items.get(child)
                if path is not None:
                    total += 1
                    if self.check_states.get(path, False):
                        checked += 1

            parent_path = self.tree_items.get(parent_id)
            if parent_path:
                if checked == total:
                    self.check_states[parent_path] = True
                    update_tree_label(parent_id, True)
                elif checked == 0:
                    self.check_states[parent_path] = False
                    update_tree_label(parent_id, False)
                else:
                    self.check_states[parent_path] = None
                    text = self.tree.item(parent_id, "text")
                    if text.startswith("[✓] ") or text.startswith("[ ] ") or text.startswith("[~] "):
                        parts = text.split(" ", 2)
                        if len(parts) >= 3:
                            icon = parts[1] if parts[1].startswith('📄') or parts[1].startswith('🐍') or parts[1].startswith('📜') else ''
                            name = parts[2] if len(parts) > 2 else ''
                        else:
                            icon = ''
                            name = text[4:]
                    else:
                        icon = ''
                        name = text
                    self.tree.item(parent_id, text=f"[~] {icon} {name}" if icon else f"[~] {name}")

            update_parents(parent_id)

        update_tree_label(item_id, new_state)
        update_children(item_id, new_state)
        update_parents(item_id)

    def select_all(self):
        """Select all items in the tree"""
        for item_id, full_path in self.tree_items.items():
            self.check_states[full_path] = True
            self.update_tree_item_label(item_id, True)
        
        # Update parent states to reflect the changes
        for item_id in self.tree_items:
            self.update_parent_states(item_id)

    def deselect_all(self):
        """Deselect all items in the tree"""
        for item_id, full_path in self.tree_items.items():
            self.check_states[full_path] = False
            self.update_tree_item_label(item_id, False)
        
        # Update parent states to reflect the changes
        for item_id in self.tree_items:
            self.update_parent_states(item_id)

    def update_tree_item_label(self, item_id, state):
        """Update the label of a single tree item"""
        text = self.tree.item(item_id, "text")
        # Extract the icon and name from the current text
        if text.startswith("[✓] ") or text.startswith("[ ] ") or text.startswith("[~] "):
            parts = text.split(" ", 2)
            if len(parts) >= 3:
                icon = parts[1] if parts[1].startswith('📄') or parts[1].startswith('🐍') or parts[1].startswith('📜') else ''
                name = parts[2] if len(parts) > 2 else ''
            else:
                icon = ''
                name = text[4:]
        else:
            icon = ''
            name = text
        
        symbol = "[✓] " if state else "[ ] "
        self.tree.item(item_id, text=f"{symbol}{icon} {name}" if icon else f"{symbol}{name}")

    def update_parent_states(self, item_id):
        """Update the state of parent items based on their children"""
        parent_id = self.tree.parent(item_id)
        if not parent_id:
            return

        all_children = self.tree.get_children(parent_id)
        checked = 0
        total = 0

        for child in all_children:
            path = self.tree_items.get(child)
            if path is not None:
                total += 1
                if self.check_states.get(path, False):
                    checked += 1

        parent_path = self.tree_items.get(parent_id)
        if parent_path:
            if checked == total:
                self.check_states[parent_path] = True
                self.update_tree_item_label(parent_id, True)
            elif checked == 0:
                self.check_states[parent_path] = False
                self.update_tree_item_label(parent_id, False)
            else:
                self.check_states[parent_path] = None
                text = self.tree.item(parent_id, "text")
                if text.startswith("[✓] ") or text.startswith("[ ] ") or text.startswith("[~] "):
                    parts = text.split(" ", 2)
                    if len(parts) >= 3:
                        icon = parts[1] if parts[1].startswith('📄') or parts[1].startswith('🐍') or parts[1].startswith('📜') else ''
                        name = parts[2] if len(parts) > 2 else ''
                    else:
                        icon = ''
                        name = text[4:]
                else:
                    icon = ''
                    name = text
                self.tree.item(parent_id, text=f"[~] {icon} {name}" if icon else f"[~] {name}")

        self.update_parent_states(parent_id)

    def get_selected_files(self):
        return [
            path for path, checked in self.check_states.items()
            if checked is True and os.path.isfile(path)
        ]

    def export_file(self):
        selected_files = self.get_selected_files()
        source_root = self.path_var.get()
        export_root = self.export_path_var.get()

        if not selected_files:
            messagebox.showinfo("No Selection", "No files selected.")
            return
        if not os.path.isdir(export_root):
            messagebox.showerror("Error", "Invalid export path.")
            return

        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(export_root, f"file_list_{now}.txt")

        with open(output_file, "w", encoding="utf-8") as out:
            for full_path in selected_files:
                rel_path = os.path.relpath(full_path, source_root)
                language = detect_language(full_path)

                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                except Exception as e:
                    print(f"Error reading {rel_path}: {e}")
                    continue

                if lines and lines[0].startswith("#!"):
                    lines = lines[1:]

                content = "".join(lines)
                out.write("="*40 + "\n")
                out.write(f"File: {rel_path}\n")
                out.write("-"*40 + "\n")
                out.write(f"```{language}\n")
                out.write(content)
                if not content.endswith("\n"):
                    out.write("\n")
                out.write("```\n\n")

        messagebox.showinfo("Export Complete", f"Exported to:\n{output_file}")

def run_app():
    root = tk.Tk()
    root.geometry("1000x750")
    root.configure(bg='#f0f0f0')
    # Set minimum window size
    root.minsize(800, 600)
    FileCompilerApp(root)
    root.mainloop()

if __name__ == "__main__":
    run_app()