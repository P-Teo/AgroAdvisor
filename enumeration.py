# Algoritmul de inferenta prin enumerare

def enumerate_all(variables, known_values, network):
    #suma de produse pentru lista de variabile 
    if len(variables) == 0:
        return 1.0

    first_variable = variables[0]
    remaining_variables = variables[1:]
    node = network.nodes[first_variable]

    if first_variable in known_values:
        probability = network.get_probability(first_variable, known_values[first_variable], known_values)
        return probability * enumerate_all(remaining_variables, known_values, network)

    total = 0.0
    for value in node.values:
        extended_values = dict(known_values)
        extended_values[first_variable] = value
        probability = network.get_probability(first_variable, value, extended_values)
        total += probability * enumerate_all(remaining_variables, extended_values, network)
    return total


def enumeration_ask(query_variable, evidence, network):
    #calculeaza distributia P
    if query_variable not in network.nodes:
        raise ValueError("Variabila interogata '" + query_variable + "' nu existăa în retea.")

    sorted_variables = network.topological_sort()
    query_node = network.nodes[query_variable]

    unnormalized = {}
    for value in query_node.values:
        extended_evidence = dict(evidence)
        extended_evidence[query_variable] = value
        unnormalized[value] = enumerate_all(sorted_variables, extended_evidence, network)

    total = sum(unnormalized.values())
    if total == 0:
        raise ValueError("Evidentele alese sunt imposibile (au probabilitatea 0).")

    result = {}
    for value in query_node.values:
        result[value] = unnormalized[value] / total
    return result


def probability_of_evidence(evidence, network):
    #calculează P(evidence)- probabilitatea ca evidentele sa apara impreuna
    sorted_variables = network.topological_sort()
    return enumerate_all(sorted_variables, dict(evidence), network)


def compute_all_posteriors(evidence, network):
    #calculează distributia fiecarui nod care nu este evidenta
    all_results = {}
    for node_name in network.topological_sort():
        if node_name not in evidence:
            all_results[node_name] = enumeration_ask(node_name, evidence, network)
    return all_results
