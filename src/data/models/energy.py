# src/data/models/energy.py
"""
Schemas esperados para cada dataset do ONS.

Cada schema define as colunas obrigatórias e seus tipos pandas.
Usado para validação após download — detecta quebras silenciosas
caso o ONS altere o formato dos arquivos.
"""
from types import MappingProxyType

# Mapeamento: nome_coluna → dtype pandas
# "datetime" é resolvido como pd.to_datetime pelo coletor
CargaDiariaSchema = MappingProxyType({
    "id_subsistema":          "str",
    "nom_subsistema":         "str",
    "din_instante":           "datetime",
    "val_cargaenergiamwmed":  "float64",
})

EARSubsistemaSchema = MappingProxyType({
    "id_subsistema":                    "str",
    "nom_subsistema":                   "str",
    "ear_data":                         "datetime",
    "ear_max_subsistema":               "float64",
    "ear_verif_subsistema_mwmes":       "float64",
    "ear_verif_subsistema_percentual":  "float64",
})

CMOSemanalSchema = MappingProxyType({
    "id_subsistema":       "str",
    "nom_subsistema":      "str",
    "din_instante":        "datetime",
    "val_cmomediasemanal": "float64",
    "val_cmoleve":         "float64",
    "val_cmomedia":        "float64",
    "val_cmopesada":       "float64",
})

CapacidadeGeracaoSchema = MappingProxyType({
    "id_subsistema":        "str",
    "nom_subsistema":       "str",
    "nom_usina":            "str",
    "nom_tipousina":        "str",
    "nom_combustivel":      "str",
    "val_potenciaefetiva":  "float64",
})

IntercambioNacionalSchema = MappingProxyType({
    "din_instante":             "datetime",
    "id_subsistema_de":         "str",
    "id_subsistema_para":       "str",
    "val_intercambiomwmed":     "float64",
})

# Registro central — facilita validação genérica no coletor
SCHEMAS: MappingProxyType = MappingProxyType({
    "carga_diaria":         CargaDiariaSchema,
    "ear_subsistema":       EARSubsistemaSchema,
    "cmo_semanal":          CMOSemanalSchema,
    "capacidade_geracao":   CapacidadeGeracaoSchema,
    "intercambio_nacional": IntercambioNacionalSchema,
})
