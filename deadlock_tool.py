import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt


# ================= DEADLOCK LOGIC ================= #

def build_wait_for_graph(processes):
    graph = {p: [] for p in processes}
    resource_owner = {}

    for p, info in processes.items():
        for r in info["holds"]:
            resource_owner[r] = p

    for p, info in processes.items():
        for r in info["waits"]:
            if r in resource_owner and resource_owner[r] != p:
                graph[p].append(resource_owner[r])

    return graph


def find_deadlock_cycle(graph):
    visited = set()
    stack = []

    def dfs(node):
        visited.add(node)
        stack.append(node)
        for neigh in graph.get(node, []):
            if neigh not in visited:
                res = dfs(neigh)
                if res:
                    return res
            elif neigh in stack:
                return stack[stack.index(neigh):]
        stack.pop()
        return None

    for n in graph:
        if n not in visited:
            res = dfs(n)
            if res:
                return res
    return []


# ================= GRAPH (HORIZONTAL MODEL) ================= #

def show_graph(graph, deadlocked_nodes):
    if not graph:
        return

    nodes = list(graph.keys())
    n = len(nodes)

    # -------- Horizontal layout for ANY number of nodes --------
    positions = {}
    start_x = - (n - 1)
    for i, node in enumerate(nodes):
        positions[node] = (start_x + 2 * i, 0)

    # Small pop-up (3:4 feel)
    fig = plt.figure(figsize=(4, 3))
    fig.canvas.manager.set_window_title("Wait-For Graph")

    # -------- Draw edges --------
    for src, dests in graph.items():
        x1, y1 = positions[src]
        for dst in dests:
            x2, y2 = positions[dst]
            plt.plot([x1, x2], [y1, y2],
                     color="black",
                     linewidth=2)

    # -------- Draw nodes --------
    for node, (x, y) in positions.items():
        color = "#ff6b6b" if node in deadlocked_nodes else "#4dabf7"

        plt.scatter(
            x, y,
            s=1200,
            color=color,
            edgecolors="black",
            linewidths=2,
            zorder=3
        )

        plt.text(
            x, y,
            node,
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
            color="black"
        )

    plt.title("Wait-For Graph (Red = Deadlocked Processes)", fontsize=10)
    plt.axis("off")
    plt.tight_layout()
    plt.show()


# ================= GUI ================= #

class DeadlockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Automated Deadlock Detection Tool")
        self.root.geometry("900x520")
        self.root.configure(bg="#0b1220")

        self.processes = ["P1", "P2", "P3"]

        self.setup_style()
        self.build_ui()
        self.load_sample()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel",
                        background="#0b1220",
                        foreground="white",
                        font=("Segoe UI", 10))

        style.configure("Header.TLabel",
                        font=("Segoe UI", 20, "bold"))

        style.configure("Sub.TLabel",
                        foreground="#cbd5e1")

        style.configure("Box.TFrame",
                        background="#0b1220",
                        borderwidth=2,
                        relief="groove")

        style.configure("TEntry",
                        fieldbackground="#0f172a",
                        foreground="white")

        style.configure("TButton",
                        background="#1f2937",
                        foreground="white",
                        padding=8)

        style.map("TButton",
                  background=[("active", "#2563eb")])

    def build_ui(self):
        ttk.Label(self.root,
                  text="Automated Deadlock Detection Tool",
                  style="Header.TLabel").pack(anchor="w", padx=20, pady=(20, 5))

        ttk.Label(self.root,
                  text="Enter which resources each process holds and which it is waiting for.\n"
                       "Resources allowed: R1, R2, R3 (comma-separated).",
                  style="Sub.TLabel").pack(anchor="w", padx=20)

        table = ttk.Frame(self.root, style="Box.TFrame", padding=15)
        table.pack(fill="x", padx=20, pady=20)

        ttk.Label(table, text="Process").grid(row=0, column=0, padx=10)
        ttk.Label(table, text="Holds").grid(row=0, column=1, padx=10)
        ttk.Label(table, text="Waits For").grid(row=0, column=2, padx=10)

        self.hold = {}
        self.wait = {}

        for i, p in enumerate(self.processes, start=1):
            ttk.Label(table, text=p).grid(row=i, column=0, pady=6)
            h = ttk.Entry(table, width=25)
            w = ttk.Entry(table, width=25)
            h.grid(row=i, column=1, padx=10)
            w.grid(row=i, column=2, padx=10)
            self.hold[p] = h
            self.wait[p] = w

        btns = ttk.Frame(self.root, style="Box.TFrame", padding=10)
        btns.pack(fill="x", padx=20)

        ttk.Button(btns, text="Detect Deadlock",
                   command=self.detect).pack(side="left", padx=8)
        ttk.Button(btns, text="Clear Inputs",
                   command=self.clear).pack(side="left", padx=8)
        ttk.Button(btns, text="Load Sample Deadlock",
                   command=self.load_sample).pack(side="left", padx=8)
        ttk.Button(btns, text="Exit",
                   command=self.root.destroy).pack(side="left", padx=8)

        self.result = tk.Label(self.root,
                               text="",
                               bg="#0b1220",
                               fg="#ef4444",
                               font=("Segoe UI", 11, "bold"))
        self.result.pack(anchor="w", padx=20, pady=15)

    def detect(self):
        processes = {
            p: {
                "holds": [x.strip() for x in self.hold[p].get().split(",") if x.strip()],
                "waits": [x.strip() for x in self.wait[p].get().split(",") if x.strip()]
            } for p in self.processes
        }

        graph = build_wait_for_graph(processes)
        cycle = find_deadlock_cycle(graph)

        if cycle:
            msg = "Deadlock detected among: " + ", ".join(cycle)
            self.result.config(text=msg, fg="#ef4444")
            messagebox.showerror("Deadlock Detected", msg)
        else:
            self.result.config(text="No deadlock detected.", fg="#22c55e")
            messagebox.showinfo("Result", "No deadlock detected.")

        show_graph(graph, cycle)

    def clear(self):
        for p in self.processes:
            self.hold[p].delete(0, tk.END)
            self.wait[p].delete(0, tk.END)
        self.result.config(text="")

    def load_sample(self):
        self.clear()
        self.hold["P1"].insert(0, "R1")
        self.wait["P1"].insert(0, "R3")
        self.hold["P2"].insert(0, "R3")
        self.wait["P2"].insert(0, "R1")
        self.hold["P3"].insert(0, "R2")
        self.wait["P3"].insert(0, "R2")


# ================= MAIN ================= #

if __name__ == "__main__":
    root = tk.Tk()
    DeadlockApp(root)
    root.mainloop()
