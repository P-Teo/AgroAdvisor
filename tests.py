#Teste pentru algoritmul de inferenta


import os

from bayesian_network import load_network_from_file
from enumeration import enumeration_ask, probability_of_evidence

base_folder = os.path.dirname(os.path.abspath(__file__))
networks_folder = os.path.join(base_folder, "retele")
validation_folder = os.path.join(base_folder, "validare")


def check(description, obtained, expected, tolerance=0.001):
    status = "OK    " if abs(obtained - expected) <= tolerance else "EROARE"
    print(status, description, "-> obtinut", round(obtained, 5), ", asteptat", expected)


def test_validation_with_course_example():
    print("Validare pe exemplul din curs (reteaua Gripa)")
    network = load_network_from_file(os.path.join(validation_folder, "gripa.json"))
    result = enumeration_ask("Gripa", {"Oboseala": "Da", "Anorexie": "Da"}, network)
    check("P(Gripa=Da | Oboseala=Da, Anorexie=Da)", result["Da"], 0.39628)
    check("P(Gripa=Nu | Oboseala=Da, Anorexie=Da)", result["Nu"], 0.60372)


def test_field_network():
    print("Reteaua cultura_camp")
    network = load_network_from_file(os.path.join(networks_folder, "cultura_camp.json"))
    for evidence in [{}, {"Boli": "Da"}, {"Randament": "Slab"}, {"Precipitatii": "Multe", "Irigare": "Da"}]:
        result = enumeration_ask("Randament", evidence, network)
        check("suma probabilitatilor pentru Randament, evidenta " + str(evidence), sum(result.values()), 1.0, 1e-9)
    check("P(evidenta) = 1 fara evidente", probability_of_evidence({}, network), 1.0, 1e-9)
    print("Predictiv : P(Randament | Boli=Da, Daunatori=Da, Fertilizare=Nu) =",
          enumeration_ask("Randament", {"Boli": "Da", "Daunatori": "Da", "Fertilizare": "Nu"}, network))
    print("Diagnostic: P(Boli | Randament=Slab) =", enumeration_ask("Boli", {"Randament": "Slab"}, network))


def test_greenhouse_network():
    print("Reteaua cultura_sera")
    network = load_network_from_file(os.path.join(networks_folder, "cultura_sera.json"))
    for evidence in [{}, {"Ventilatie": "Nu"}, {"Randament": "Slab"}, {"Tratament_fungicid": "Nu", "Umiditate_aer": "Ridicata"}]:
        result = enumeration_ask("Randament", evidence, network)
        check("suma probabilitatilor pentru Randament, evidenta " + str(evidence), sum(result.values()), 1.0, 1e-9)
    check("P(evidenta) = 1 fara evidente", probability_of_evidence({}, network), 1.0, 1e-9)
    print("Predictiv : P(Randament | Ventilatie=Nu, Tratament_fungicid=Nu) =",
          enumeration_ask("Randament", {"Ventilatie": "Nu", "Tratament_fungicid": "Nu"}, network))
    print("Diagnostic: P(Ventilatie | Randament=Slab) =", enumeration_ask("Ventilatie", {"Randament": "Slab"}, network))


if __name__ == "__main__":
    test_validation_with_course_example()
    test_field_network()
    test_greenhouse_network()
