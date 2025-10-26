import tkinter as tk
from tkinter import messagebox
import collections

class CycleDetectorApp:
    def __init__(self, master):
        self.master = master
        master.title("Cycle Detection System (DFS)")
        master.geometry("600x700")
        master.resizable(False, False)

        self.graph = collections.defaultdict(list)
        self.cycle_path = []

        # --- Headline ---
        self.headline_label = tk.Label(master, text="Cycle Detection System", font=("Arial", 16, "bold"))
        self.headline_label.pack(pady=10)

        # --- Input Frame ---
        self.input_frame = tk.Frame(master)
        self.input_frame.pack(pady=5)

        tk.Label(self.input_frame, text="From Node:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.from_entry = tk.Entry(self.input_frame, width=10)
        self.from_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.input_frame, text="To Node:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.to_entry = tk.Entry(self.input_frame, width=10)
        self.to_entry.grid(row=1, column=1, padx=5, pady=5)

        # --- Buttons Frame ---
        self.button_frame = tk.Frame(master)
        self.button_frame.pack(pady=10)

        self.add_button = tk.Button(self.button_frame, text="Add Dependency", command=self.add_dependency,
                                    bg="blue", fg="white", width=18, height=2)
        self.add_button.grid(row=0, column=0, padx=10, pady=5)

        self.check_button = tk.Button(self.button_frame, text="Check for Cycles", command=self.check_for_cycles,
                                      bg="green", fg="white", width=18, height=2)
        self.check_button.grid(row=0, column=1, padx=10, pady=5)

        self.clear_button = tk.Button(self.button_frame, text="Clear Graph", command=self.clear_graph,
                                     bg="red", fg="white", width=18, height=2)
        self.clear_button.grid(row=0, column=2, padx=10, pady=5)

        # --- Dependencies Display ---
        tk.Label(master, text="Current Dependencies:", font=("Arial", 12, "bold")).pack(pady=5)
        self.dependency_text = tk.Text(master, height=15, width=50, state="disabled", wrap="word")
        self.dependency_text.pack(pady=5)

        # --- Status Label ---
        self.status_label = tk.Label(master, text="", font=("Arial", 12, "bold"), wraplength=500)
        self.status_label.pack(pady=10)

    def add_dependency(self):
        from_node = self.from_entry.get().strip()
        to_node = self.to_entry.get().strip()

        if not from_node or not to_node:
            messagebox.showwarning("Input Error", "Both 'From Node' and 'To Node' fields must be filled.")
            return

        if to_node not in self.graph[from_node]: # Avoid duplicate edges
            self.graph[from_node].append(to_node)
            # Ensure 'to_node' is also a key in the graph, even if it has no outgoing edges yet
            if to_node not in self.graph:
                self.graph[to_node] = []
            self.update_dependency_display()
            self.from_entry.delete(0, tk.END)
            self.to_entry.delete(0, tk.END)
            self.status_label.config(text="", fg="black") # Clear status on new dependency
        else:
            messagebox.showinfo("Duplicate Dependency", f"Dependency {from_node} -> {to_node} already exists.")

    def update_dependency_display(self):
        self.dependency_text.config(state="normal")
        self.dependency_text.delete(1.0, tk.END)
        
        display_lines = []
        sorted_nodes = sorted(self.graph.keys()) # Sort for consistent display
        for node in sorted_nodes:
            if self.graph[node]:
                display_lines.append(f"{node} -> {', '.join(sorted(self.graph[node]))}")
            elif not self.graph[node] and node not in [item for sublist in self.graph.values() for item in sublist]:
                # Only show isolated nodes if they are not targets of other nodes
                display_lines.append(f"{node} (isolated)")

        self.dependency_text.insert(tk.END, "\n".join(display_lines))
        self.dependency_text.config(state="disabled")

    def _dfs_detect_cycle(self):
        visited = set()
        recursion_stack = set()
        parent_map = {}
        self.cycle_path = [] # Reset cycle path for each check

        def dfs(node):
            visited.add(node)
            recursion_stack.add(node)

            for neighbor in self.graph.get(node, []):
                if neighbor not in visited:
                    parent_map[neighbor] = node
                    if dfs(neighbor):
                        return True
                elif neighbor in recursion_stack:
                    # Cycle detected
                    self.cycle_path.append(neighbor)
                    current = node
                    while current != neighbor:
                        self.cycle_path.append(current)
                        current = parent_map[current]
                    self.cycle_path.append(neighbor) # Complete the cycle
                    self.cycle_path.reverse()
                    return True
            
            recursion_stack.remove(node)
            return False

        # Iterate over all nodes to ensure all disconnected components are checked
        all_nodes = set(self.graph.keys())
        for targets in self.graph.values():
            all_nodes.update(targets)

        for node in sorted(list(all_nodes)): # Sort for consistent behavior
            if node not in visited:
                if dfs(node):
                    return True, self.cycle_path
        
        return False, []

    def check_for_cycles(self):
        if not self.graph:
            self.status_label.config(text="No dependencies added yet.", fg="orange")
            return

        cycle_found, path = self._dfs_detect_cycle()

        if cycle_found:
            path_str = " → ".join(path)
            self.status_label.config(text=f"❌ Cycle detected between {path_str}.", fg="red")
        else:
            self.status_label.config(text="✅ No cycles found. System is valid.", fg="green")

    def clear_graph(self):
        self.graph = collections.defaultdict(list)
        self.cycle_path = []
        self.dependency_text.config(state="normal")
        self.dependency_text.delete(1.0, tk.END)
        self.dependency_text.config(state="disabled")
        self.status_label.config(text="", fg="black")
        messagebox.showinfo("Graph Cleared", "All dependencies have been cleared.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CycleDetectorApp(root)
    root.mainloop()
