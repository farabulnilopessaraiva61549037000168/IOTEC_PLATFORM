# ============================================
# Arquivo: IOBooster_Main.py
# Plataforma de conceituação de dispositivo
# Autor: IO Booster Systems
# ============================================

from modules.device_designer import DeviceDesigner
from modules.wearable_designer import WearableDesigner
from modules.product_variants import ProductFactory
from modules.pricing import PriceCalculator
from modules.documentation import DocumentationBuilder

def main():
    # Inicializa criadores de design
    phone = DeviceDesigner()
    bracelet = WearableDesigner()
    
    # Cria modelo base
    model = ProductFactory.create_model("ULTRA")

    # Aplica design fechado aprovado
    phone.generate_design(model)
    bracelet.generate_design(model)

    # Calcula custo e preço sugerido
    price = PriceCalculator.calculate(model)

    # Gera documentação técnica
    DocumentationBuilder.build(model, price)

    print("Projeto IO Booster gerado com sucesso.")

if __name__ == "__main__":
    main()

# ============================================
# Fim do arquivo: IOBooster_Main.py
# ============================================
