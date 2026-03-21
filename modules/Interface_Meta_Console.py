def menu():
    engine = ThreeBrainsEngine()

    while True:
        print("""
==============================
🧠 META-CONSOLE DO NÚCLEO
==============================

1 - Executar análise completa
2 - Mostrar mapa atual
0 - Sair
""")

        cmd = input("Comando: ")

        if cmd == "1":
            engine.run()

        elif cmd == "2":
            if Path("core_map.json").exists():
                with open("core_map.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                print("\n📊 IDENTIDADE:", data["identity"])
                print("Módulos:", len(data["modules"]))
            else:
                print("Mapa ainda não criado.")

        elif cmd == "0":
            print("Encerrando Meta-Console.")
