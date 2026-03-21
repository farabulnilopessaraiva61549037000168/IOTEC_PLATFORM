import json
import pandas as pd

def generate_bom():
    with open("database/components.json") as f:
        components = json.load(f)

    df = pd.DataFrame(components)
    df.to_csv("outputs/BOM.csv", index=False)
    print("BOM generated: outputs/BOM.csv")

if __name__ == "__main__":
    generate_bom()
