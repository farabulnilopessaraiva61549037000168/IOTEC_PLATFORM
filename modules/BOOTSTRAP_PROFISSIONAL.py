from core.kernel import Kernel
from engines.loader import carregar_engines
from licenses.manager import validar_licenca

CLIENTE = "client_x"

if not validar_licenca(CLIENTE):
    print("Licença inválida.")
    exit()

kernel = Kernel()
engines = carregar_engines(CLIENTE)

for engine in engines:
    kernel.register(engine)

kernel.start()