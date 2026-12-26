# refaz todas as pecas: duas montagens em paralelo, depois duas de sombra
f='tri|ao |ajustado|Error|line [0-9]'
(python tools/bl.py blender/roupas.py monta base | grep -E "$f" | grep -v INFO) & (python tools/bl.py blender/roupas.py monta camisas | grep -E "$f"| grep -v INFO) & wait
(python tools/bl.py blender/roupas.py assa pecas | grep -E "$f"| grep -v INFO) & (python tools/bl.py blender/roupas.py assa camisas | grep -E "$f"| grep -v INFO) & wait
