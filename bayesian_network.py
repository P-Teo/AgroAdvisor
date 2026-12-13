#structura retelei
#incarcare retea

import itertools
import json


class Node:
    #nod din retea
    def __init__(self, name, values, parents, probability_table):
        self.name = name                          
        self.values = values                     
        self.parents = parents                    
        self.probability_table = probability_table

    def get_probability(self, value, parent_values):
        table_row = self.probability_table[tuple(parent_values)]
        value_position = self.values.index(value)
        return table_row[value_position]


class BayesianNetwork:
    #retea
    def __init__(self, name):
        self.name = name
        self.nodes = {}             
        self.sorted_names = []      

    def add_node(self, node):
        self.nodes[node.name] = node

    def get_children(self, node_name):
        children = []
        for other_node in self.nodes.values():
            if node_name in other_node.parents:
                children.append(other_node.name)
        return children

    def topological_sort(self):
        # algoritmul lui Kahn din curs
        remaining_parents = {}
        for node in self.nodes.values():
            remaining_parents[node.name] = len(node.parents)

        nodes_without_parents = []
        for node_name in self.nodes:
            if remaining_parents[node_name] == 0:
                nodes_without_parents.append(node_name)

        sorted_list = []  
        while len(nodes_without_parents) > 0:
            current_name = nodes_without_parents.pop(0)
            sorted_list.append(current_name)
            for child_name in self.get_children(current_name):
                remaining_parents[child_name] -= 1
                if remaining_parents[child_name] == 0:
                    nodes_without_parents.append(child_name)

        if len(sorted_list) != len(self.nodes):
            raise ValueError("Graful are cel putin un ciclu, deci nu este o retea bayesiana valida.")

        self.sorted_names = sorted_list
        return sorted_list


    def check_validity(self):
        # toti parintii exista
        for node in self.nodes.values():
            for parent_name in node.parents:
                if parent_name not in self.nodes:
                    raise ValueError(
                        "Nodul '" + node.name + "' are parintele '" + parent_name + "', care nu exista.")

        # aciclic
        self.topological_sort()

        # tabelele de probabilitati sa fie corecte
        for node in self.nodes.values():
            parent_value_lists = [self.nodes[parent_name].values for parent_name in node.parents]
            for parent_combination in itertools.product(*parent_value_lists):
                if parent_combination not in node.probability_table:
                    raise ValueError( "Nodul '" + node.name + "' nu are rand in tabel pentru combinatia " + str(parent_combination))
                row = node.probability_table[parent_combination]
                if len(row) != len(node.values):
                    raise ValueError( "Nodul '" + node.name + "': randul " + str(parent_combination) + " nu are tot atatea probabilitati cat valori are nodul.")
                if any(probability < 0 for probability in row):
                    raise ValueError("Nodul '" + node.name + "' are probabilitati negative.")
                if abs(sum(row) - 1.0) > 0.001:
                    raise ValueError( "Nodul '" + node.name + "': suma probabilitatilor pe randul " + str(parent_combination) + " nu este 1.")


    def get_probability(self, node_name, value, assignment):
        node = self.nodes[node_name]
        parent_values = []
        for parent_name in node.parents:
            parent_values.append(assignment[parent_name])
        return node.get_probability(value, parent_values)

    def get_levels(self):
        #0 pentru nodurile fara parinti
        levels = {}
        for node_name in self.sorted_names:
            node = self.nodes[node_name]
            if len(node.parents) == 0:
                levels[node_name] = 0
            else:
                parent_levels = [levels[parent_name] for parent_name in node.parents]
                levels[node_name] = max(parent_levels) + 1
        return levels


#citire din fisier
def load_network_from_file(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    network = BayesianNetwork(data.get("name", "Retea fara nume"))

    for node_data in data["nodes"]:
        probability_table = {}
        for key_text, row in node_data["table"].items():
            if key_text == "":
                parent_values = ()
            else:
                parent_values = tuple(key_text.split(","))
            probability_table[parent_values] = row

        node = Node(node_data["name"], node_data["values"], node_data["parents"], probability_table)
        network.add_node(node)

    network.check_validity()  
    return network
