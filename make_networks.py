# Script care genereaza fisierele JSON ale retelelor

import itertools
import json
import os

base_folder = os.path.dirname(os.path.abspath(__file__))
YES_NO = ["Da", "Nu"]


def write_network(folder_name, file_name, network_name, nodes):
    lines = ['{', '  "name": ' + json.dumps(network_name, ensure_ascii=False) + ',', '  "nodes": [']
    for index, node in enumerate(nodes):
        lines.append('    {')
        lines.append('      "name": "' + node["name"] + '",')
        lines.append('      "values": ' + json.dumps(node["values"]) + ',')
        lines.append('      "parents": ' + json.dumps(node["parents"]) + ',')
        lines.append('      "table": {')
        rows = list(node["table"].items())
        for row_index, (key, row) in enumerate(rows):
            comma = "," if row_index < len(rows) - 1 else ""
            lines.append('        "' + key + '": ' + json.dumps(row) + comma)
        lines.append('      }')
        lines.append('    }' + ("," if index < len(nodes) - 1 else ""))
    lines += ['  ]', '}']
    folder = os.path.join(base_folder, folder_name)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, file_name), "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")


def yield_row(penalty):
    #transforma o penalizare in Slab, Mediu, Bun
    bad = round(min(0.90, 0.05 + 0.17 * penalty), 3)
    good = round(max(0.02, 0.70 - 0.16 * penalty), 3)
    medium = round(1 - bad - good, 3)
    if medium < 0:
        good = round(good + medium, 3)
        medium = 0.0
    return [bad, medium, good]


# Reteaua 1: cultura in camp
moisture_values = ["Scazuta", "Optima", "Excesiva"]
temperature_values = ["Scazuta", "Moderata", "Ridicata"]

moisture_table = {
    "Putine,Da": [0.20, 0.70, 0.10], "Putine,Nu": [0.75, 0.23, 0.02],
    "Normale,Da": [0.05, 0.65, 0.30], "Normale,Nu": [0.20, 0.70, 0.10],
    "Multe,Da": [0.01, 0.29, 0.70], "Multe,Nu": [0.05, 0.50, 0.45],
}
disease_by_moisture = {"Scazuta": [0.05, 0.10, 0.15], "Optima": [0.08, 0.15, 0.25], "Excesiva": [0.25, 0.45, 0.60]}
disease_table = {}
for moisture in moisture_values:
    for temperature_index, temperature in enumerate(temperature_values):
        probability = disease_by_moisture[moisture][temperature_index]
        disease_table[moisture + "," + temperature] = [probability, round(1 - probability, 3)]
pests_table = {"Scazuta": [0.10, 0.90], "Moderata": [0.25, 0.75], "Ridicata": [0.45, 0.55]}

field_yield_table = {}
for moisture, fertilized, disease, pests in itertools.product(moisture_values, YES_NO, YES_NO, YES_NO):
    penalty = 0.0
    if moisture == "Scazuta":
        penalty += 1.0
    elif moisture == "Excesiva":
        penalty += 0.8
    if fertilized == "Nu":
        penalty += 1.0
    if disease == "Da":
        penalty += 1.5
    if pests == "Da":
        penalty += 1.0
    field_yield_table[",".join([moisture, fertilized, disease, pests])] = yield_row(penalty)

field_nodes = [
    {"name": "Precipitatii", "values": ["Putine", "Normale", "Multe"], "parents": [], "table": {"": [0.30, 0.50, 0.20]}},
    {"name": "Temperatura", "values": temperature_values, "parents": [], "table": {"": [0.20, 0.55, 0.25]}},
    {"name": "Irigare", "values": YES_NO, "parents": [], "table": {"": [0.40, 0.60]}},
    {"name": "Fertilizare", "values": YES_NO, "parents": [], "table": {"": [0.60, 0.40]}},
    {"name": "Umiditate_sol", "values": moisture_values, "parents": ["Precipitatii", "Irigare"], "table": moisture_table},
    {"name": "Boli", "values": YES_NO, "parents": ["Umiditate_sol", "Temperatura"], "table": disease_table},
    {"name": "Daunatori", "values": YES_NO, "parents": ["Temperatura"], "table": pests_table},
    {"name": "Randament", "values": ["Slab", "Mediu", "Bun"],
     "parents": ["Umiditate_sol", "Fertilizare", "Boli", "Daunatori"], "table": field_yield_table},
]
write_network("retele", "cultura_camp.json", "AgroAdvisor - cultura in camp", field_nodes)

# Retea de validare: Gripa (din curs)
flu_nodes = [
    {"name": "Gripa", "values": YES_NO, "parents": [], "table": {"": [0.1, 0.9]}},
    {"name": "Abces", "values": YES_NO, "parents": [], "table": {"": [0.05, 0.95]}},
    {"name": "Febra", "values": YES_NO, "parents": ["Gripa", "Abces"],
     "table": {"Da,Da": [0.8, 0.2], "Da,Nu": [0.7, 0.3], "Nu,Da": [0.25, 0.75], "Nu,Nu": [0.05, 0.95]}},
    {"name": "Oboseala", "values": YES_NO, "parents": ["Febra"], "table": {"Da": [0.6, 0.4], "Nu": [0.2, 0.8]}},
    {"name": "Anorexie", "values": YES_NO, "parents": ["Febra"], "table": {"Da": [0.5, 0.5], "Nu": [0.1, 0.9]}},
]
write_network("validare", "gripa.json", "Gripa (exemplul din curs, doar pentru validare)", flu_nodes)
