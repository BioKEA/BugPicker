"""Canonical BugPicker taxonomy groups and legacy-model consolidation."""

INSECT_ORDERS = [
    "Archaeognatha", "Blattodea", "Coleoptera", "Dermaptera", "Diptera",
    "Embioptera", "Ephemeroptera", "Grylloblattodea", "Hemiptera",
    "Hymenoptera", "Lepidoptera", "Mantodea", "Mantophasmatodea",
    "Mecoptera", "Megaloptera", "Neuroptera", "Odonata", "Orthoptera",
    "Phasmatodea", "Plecoptera", "Psocodea", "Raphidioptera",
    "Siphonaptera", "Strepsiptera", "Thysanoptera", "Trichoptera",
    "Zoraptera", "Zygentoma",
]

ENTOGNATHA_GROUPS = ["Collembola", "Diplura", "Protura"]
BROADER_ARTHROPOD_GROUPS = ["Arachnida", "Crustacea", "Myriapoda"]
TAXONOMIC_GROUPS = INSECT_ORDERS + ENTOGNATHA_GROUPS + BROADER_ARTHROPOD_GROUPS
REVIEW_TAXONOMIC_GROUPS = TAXONOMIC_GROUPS + ["Other Arthropoda", "Unidentified"]

COLLEMBOLA = {"Collembola", "Entomobryomorpha", "Neelipleona", "Poduromorpha", "Symphypleona"}
ARACHNIDA = {
    "Arachnida", "Araneae", "Ixodida", "Mesostigmata", "Opiliones",
    "Pseudoscorpiones", "Sarcoptiformes", "Trombidiformes",
}
CRUSTACEA = {
    "Crustacea", "Amphipoda", "Anomopoda", "Anostraca", "Cumacea",
    "Cyclopoida", "Isopoda", "Mysida", "Onychopoda", "Podocopida",
}
MYRIAPODA = {"Myriapoda", "Julida", "Lithobiomorpha", "Polyxenida"}


def canonical_taxonomic_group(value: object) -> str:
    name = str(value or "").strip().rstrip("?").strip()
    if name in COLLEMBOLA:
        return "Collembola"
    if name in ARACHNIDA:
        return "Arachnida"
    if name in CRUSTACEA:
        return "Crustacea"
    if name in MYRIAPODA:
        return "Myriapoda"
    return name


def group_indices(source_names: list[str]) -> dict[str, list[int]]:
    result = {name: [] for name in TAXONOMIC_GROUPS}
    for index, source_name in enumerate(source_names):
        group = canonical_taxonomic_group(source_name)
        if group in result:
            result[group].append(index)
    return result
