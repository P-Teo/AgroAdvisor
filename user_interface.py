# Interfata grafica

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from bayesian_network import load_network_from_file
from enumeration import enumeration_ask, probability_of_evidence, compute_all_posteriors

NOT_OBSERVED_TEXT = "(neobservat)"
CANVAS_WIDTH = 640
CANVAS_HEIGHT = 440
NODE_BOX_WIDTH = 116
NODE_BOX_HEIGHT = 36


class AgroAdvisorApplication:
    #fereastra principala a aplicatiei

    def __init__(self, window):
        self.window = window
        self.window.title("AgroAdvisor - inferenta prin enumerare in retele bayesiene")
        self.network = None
        self.node_positions = {}        
        self.evidence_selectors = {}  
        self.create_widgets()

        # incarcare automata
        default_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retele")
        default_file = os.path.join(default_folder, "cultura_camp.json")
        if os.path.exists(default_file):
            self.load_network(default_file)

    
    # construirea ferestrei
    def create_widgets(self):
        top_frame = ttk.Frame(self.window, padding=6)
        top_frame.pack(fill="x")
        ttk.Button(top_frame, text="Deschide retea...", command=self.open_network_dialog).pack(side="left")
        self.network_label = ttk.Label(top_frame, text="Nicio retea incarcata")
        self.network_label.pack(side="left", padx=10)

        main_frame = ttk.Frame(self.window, padding=6)
        main_frame.pack(fill="both", expand=True)

        # Stanga: graful
        self.canvas = tk.Canvas(main_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, background="white", highlightthickness=1, highlightbackground="gray")
        self.canvas.pack(side="left")

        # Dreapta: evidente, interogare, rezultate
        right_frame = ttk.Frame(main_frame, padding=(10, 0))
        right_frame.pack(side="left", fill="y")

        ttk.Label(right_frame, text="Evidente (valori observate):", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        self.evidence_frame = ttk.Frame(right_frame)
        self.evidence_frame.pack(anchor="w", pady=4)

        ttk.Label(right_frame, text="Variabila interogata:", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(10, 0))
        self.query_selector = ttk.Combobox(right_frame, state="readonly", width=22)
        self.query_selector.pack(anchor="w", pady=4)
        self.query_selector.bind("<<ComboboxSelected>>", lambda event: self.draw_graph())

        buttons_frame = ttk.Frame(right_frame)
        buttons_frame.pack(anchor="w", pady=6)
        ttk.Button(buttons_frame, text="Calculeaza", command=self.calculate_query).grid(row=0, column=0, padx=2, pady=2)
        ttk.Button(buttons_frame, text="Toate nodurile", command=self.calculate_all_nodes).grid(row=0, column=1, padx=2, pady=2)
        ttk.Button(buttons_frame, text="P(evidenta)", command=self.calculate_evidence_probability).grid(row=1, column=0, padx=2, pady=2)
        ttk.Button(buttons_frame, text="Sterge evidentele", command=self.clear_evidence).grid(row=1, column=1, padx=2, pady=2)

        ttk.Label(right_frame, text="Rezultate:", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        self.results_text = tk.Text(right_frame, width=38, height=14, state="disabled")
        self.results_text.pack(anchor="w", pady=4)

    
    # incarcarea retelei
    def open_network_dialog(self):
        start_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retele")
        file_path = filedialog.askopenfilename(
            title="Alege fisierul retelei", initialdir=start_folder,
            filetypes=[("Fisiere JSON", "*.json")])
        if file_path:
            self.load_network(file_path)

    def load_network(self, file_path):
        try:
            self.network = load_network_from_file(file_path)
        except Exception as error:
            messagebox.showerror("Eroare la citirea retelei", str(error))
            return

        self.network_label.config(text="Retea: " + self.network.name + "  (" + os.path.basename(file_path) + ")")
        self.compute_node_positions()
        self.create_evidence_selectors()
        self.query_selector.config(values=self.network.sorted_names)
        self.query_selector.set(self.network.sorted_names[-1])
        self.show_message("Retea incarcata.\nAlege evidentele si variabila interogata,\napoi apasa „Calculeaza”.")
        self.draw_graph()

    def create_evidence_selectors(self):
        for child_widget in self.evidence_frame.winfo_children():
            child_widget.destroy()
        self.evidence_selectors = {}

        row_number = 0
        for node_name in self.network.sorted_names:
            node = self.network.nodes[node_name]
            ttk.Label(self.evidence_frame, text=node_name + ":").grid(row=row_number, column=0, sticky="w", padx=2, pady=1)
            selector = ttk.Combobox(self.evidence_frame, state="readonly", width=16,
                                    values=[NOT_OBSERVED_TEXT] + node.values)
            selector.set(NOT_OBSERVED_TEXT)
            selector.grid(row=row_number, column=1, padx=2, pady=1)
            selector.bind("<<ComboboxSelected>>", lambda event: self.draw_graph())
            self.evidence_selectors[node_name] = selector
            row_number += 1

    # desenarea grafului
    def compute_node_positions(self):
        levels = self.network.get_levels()
        max_level = max(levels.values())

        nodes_on_level = {}
        for node_name in self.network.sorted_names:
            nodes_on_level.setdefault(levels[node_name], []).append(node_name)

        self.node_positions = {}
        top_margin = 40
        if max_level > 0:
            vertical_step = (CANVAS_HEIGHT - 2 * top_margin) / max_level
        else:
            vertical_step = 0

        for level, names_on_this_level in nodes_on_level.items():
            count = len(names_on_this_level)
            for index, node_name in enumerate(names_on_this_level):
                x = CANVAS_WIDTH * (index + 1) / (count + 1)
                y = top_margin + level * vertical_step
                self.node_positions[node_name] = (x, y)

    def read_evidence(self):
        evidence = {}
        for node_name, selector in self.evidence_selectors.items():
            chosen_value = selector.get()
            if chosen_value != NOT_OBSERVED_TEXT:
                evidence[node_name] = chosen_value
        return evidence

    def draw_graph(self):
        self.canvas.delete("all")
        if self.network is None:
            return

        evidence = self.read_evidence()
        query_name = self.query_selector.get()

        # Arcele 
        for node_name in self.network.sorted_names:
            for parent_name in self.network.nodes[node_name].parents:
                parent_x, parent_y = self.node_positions[parent_name]
                child_x, child_y = self.node_positions[node_name]
                self.canvas.create_line(parent_x, parent_y + NODE_BOX_HEIGHT / 2, child_x, child_y - NODE_BOX_HEIGHT / 2, arrow=tk.LAST, width=1.5, fill="#555555")

        # Nodurile
        for node_name in self.network.sorted_names:
            x, y = self.node_positions[node_name]
            if node_name in evidence:
                fill_color = "#c8c8c8"       
            elif node_name == query_name:
                fill_color = "#ffb957"       
            else:
                fill_color = "white"

            self.canvas.create_rectangle(x - NODE_BOX_WIDTH / 2, y - NODE_BOX_HEIGHT / 2, x + NODE_BOX_WIDTH / 2, y + NODE_BOX_HEIGHT / 2, fill=fill_color, outline="black", width=2)
            if node_name in evidence:
                label = node_name + "\n= " + evidence[node_name]
            else:
                label = node_name
            self.canvas.create_text(x, y, text=label, font=("TkDefaultFont", 9), justify="center")

    # butoane
    def show_message(self, text):
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", "end")
        self.results_text.insert("end", text)
        self.results_text.config(state="disabled")

    def format_distribution(self, node_name, distribution):
        lines = []
        for value, probability in distribution.items():
            lines.append("  " + node_name + " = " + value + ":  " + format(probability * 100, ".2f") + " %")
        return "\n".join(lines)

    def describe_evidence(self, evidence):
        if len(evidence) == 0:
            return "fara evidente"
        parts = []
        for node_name, value in evidence.items():
            parts.append(node_name + "=" + value)
        return ", ".join(parts)

    def calculate_query(self):
        if self.network is None:
            return
        evidence = self.read_evidence()
        query_name = self.query_selector.get()
        if query_name in evidence:
            messagebox.showinfo("Atentie", "Variabila interogata este deja evidenta. Alege alt nod sau seteaza-o ca neobservata.")
            return
        try:
            distribution = enumeration_ask(query_name, evidence, self.network)
        except ValueError as error:
            messagebox.showerror("Eroare", str(error))
            return
        text = "P(" + query_name + " | " + self.describe_evidence(evidence) + "):\n\n"
        text += self.format_distribution(query_name, distribution)
        self.show_message(text)

    def calculate_all_nodes(self):
        if self.network is None:
            return
        evidence = self.read_evidence()
        try:
            all_results = compute_all_posteriors(evidence, self.network)
        except ValueError as error:
            messagebox.showerror("Eroare", str(error))
            return
        text = "Toate nodurile (" + self.describe_evidence(evidence) + "):\n"
        for node_name, distribution in all_results.items():
            text += "\n" + self.format_distribution(node_name, distribution) + "\n"
        self.show_message(text)

    def calculate_evidence_probability(self):
        if self.network is None:
            return
        evidence = self.read_evidence()
        probability = probability_of_evidence(evidence, self.network)
        text = "P(" + self.describe_evidence(evidence) + ") =\n  " + format(probability, ".6f")
        text += "\n  (" + format(probability * 100, ".4f") + " %)"
        self.show_message(text)

    def clear_evidence(self):
        for selector in self.evidence_selectors.values():
            selector.set(NOT_OBSERVED_TEXT)
        self.draw_graph()
        self.show_message("Evidentele au fost sterse.")
