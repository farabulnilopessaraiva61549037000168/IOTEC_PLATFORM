import json
from datetime import datetime

class IntracamaratyEngine:

    def __init__(self):

        self.countries = self.load_json("countries.json")
        self.relations = self.load_json("relations.json")

    def load_json(self, file):

        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)

    def country_profiles(self):

        profiles = []

        for c in self.countries:

            profiles.append({
                "name": c["name"],
                "region": c["region"],
                "priority": c["priority"]
            })

        return profiles

    def bilateral_matrix(self):

        matrix = []

        for r in self.relations:

            matrix.append(
                f'{r["a"]} ↔ {r["b"]} : {r["type"]}'
            )

        return matrix

    def generate_snapshot(self):

        data = {
            "timestamp": datetime.now().isoformat(),
            "countries": len(self.countries),
            "relations": len(self.relations)
        }

        return data