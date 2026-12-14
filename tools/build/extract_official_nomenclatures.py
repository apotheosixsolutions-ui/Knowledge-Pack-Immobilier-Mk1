#!/usr/bin/env python3
"""STRUCTURE — extraction mécanique des nomenclatures officielles ADEME utiles au relevé.

Entrée : packs/immobilier/harvest/ademe_observatoire_dpe/{enum_tables.json, enums.json, manifest.json}
Sortie : packs/immobilier/nomenclatures/officielles/<nom>.json (format core/schemas/nomenclature.schema.json)
Aucune valeur n'est modifiée : libellés et métadonnées sont recopiés tels quels.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / "packs/immobilier/harvest/ademe_observatoire_dpe"
OUT = ROOT / "packs/immobilier/nomenclatures/officielles"

SELECTION = {
    # nom_enum ADEME : libellé de la nomenclature dans le pack
    "periode_construction": "Période de construction",
    "periode_isolation": "Période d'isolation",
    "zone_climatique": "Zone climatique",
    "classe_altitude": "Classe d'altitude",
    "classe_inertie": "Classe d'inertie",
    "type_adjacence": "Type d'adjacence d'une paroi",
    "cfg_isolation_lnc": "Configuration d'isolation local chauffé / local non chauffé",
    "materiaux_structure_mur": "Matériau de structure des murs",
    "type_isolation": "Type d'isolation d'une paroi",
    "type_doublage": "Type de doublage d'un mur",
    "type_plancher_bas": "Type de plancher bas",
    "type_plancher_haut": "Type de plancher haut",
    "type_vitrage": "Type de vitrage",
    "inclinaison_vitrage": "Inclinaison du vitrage",
    "type_materiaux_menuiserie": "Matériau de menuiserie",
    "type_baie": "Type de baie",
    "type_pose": "Type de pose de menuiserie",
    "type_gaz_lame": "Gaz de remplissage de la lame",
    "orientation": "Orientation (méthode 3CL)",
    "type_fermeture": "Type de fermeture de baie",
    "type_porte": "Type de porte",
    "type_liaison": "Type de liaison (pont thermique)",
    "type_ventilation": "Type de ventilation",
    "type_generateur_fr": "Type de générateur de froid",
    "type_installation_solaire": "Type d'installation solaire thermique",
    "type_installation": "Type d'installation (individuelle / collective)",
    "usage_generateur": "Usage du générateur",
    "type_generateur_ch": "Type de générateur de chauffage",
    "type_emission_distribution": "Type d'émetteur / distribution de chauffage",
    "temp_distribution_ch": "Température de distribution du chauffage",
    "equipement_intermittence": "Équipement d'intermittence",
    "type_regulation": "Type de régulation",
    "periode_installation_emetteur": "Période d'installation des émetteurs",
    "type_chauffage": "Type de chauffage (central / divisé)",
    "type_generateur_ecs": "Type de générateur d'ECS",
    "bouclage_reseau_ecs": "Bouclage du réseau d'ECS",
    "type_stockage_ecs": "Type de stockage d'ECS",
    "type_enr": "Production d'électricité renouvelable",
    "orientation_pv": "Orientation des capteurs photovoltaïques",
    "inclinaison_pv": "Inclinaison des capteurs photovoltaïques",
    "type_energie": "Type d'énergie",
    "position_etage_logement": "Position du logement dans l'immeuble",
    "typologie_logement": "Typologie du logement",
    "origine_donnee": "Origine de la donnée",
    "methode_saisie_u": "Méthode de saisie du U d'une paroi",
    "type_justificatif": "Type de justificatif",
    "methode_application_dpe_log": "Méthode d'application du DPE logement",
}


def main():
    tables = json.loads((H / "enum_tables.json").read_text(encoding="utf-8"))
    enums = json.loads((H / "enums.json").read_text(encoding="utf-8"))
    man = json.loads((H / "manifest.json").read_text(encoding="utf-8"))
    versions = (H / "versions.yml").read_text(encoding="utf-8")
    mdd_version = versions.split("model_dpe")[1].split("version :")[1].split("\n")[0].strip()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, label in SELECTION.items():
        rows = tables.get(name)
        if not rows:
            raise SystemExit(f"table absente : {name}")
        valeurs = []
        for r in rows:
            if "id" not in r:
                continue
            code = r["id"]
            lib = r.get("lib") or enums[name][str(code)]
            meta = {k: v for k, v in r.items() if k not in ("id", "lib")}
            v = {"code": code, "label": str(lib)}
            if meta:
                v["metadonnees"] = meta
            valeurs.append(v)
        doc = {
            "id": f"immo:n:ademe.{name}",
            "label": label,
            "type": "officielle_extraite",
            "description": f"Énumérateur officiel « {name} » du modèle de données DPE (ADEME/CSTB), recopié sans modification.",
            "referentiel": {"nom": "ADEME observatoire DPE — enum_tables", "table": name,
                            "commit": man["commit"], "date_commit": man["commit_date"]},
            "version_referentiel": f"modèle DPE {mdd_version}",
            "valeurs": valeurs,
            "sources": [{"id": "src:ademe-observatoire-dpe", "ref": f"modele_donnee/enum_tables.xlsx, feuille {name}"}],
            "genere_par": "tools/build/extract_official_nomenclatures.py",
        }
        (OUT / f"ademe.{name}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(SELECTION)} nomenclatures officielles écrites dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
