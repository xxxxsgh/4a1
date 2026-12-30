# Fontes dos cenários

Os arquivos de `../mundos/` são gerados por estes scripts com o Blender 4.5 como módulo do Python (`pip install bpy==4.5.*`, Python 3.11), mais numpy e Pillow. O jogo não usa nada desta pasta.

- `get.py`: baixa as texturas da Poly Haven (CC0); `texs.py`: converte para webp
- `arte.py`: vitrais, estandartes, tapete e janela
- `sala.py ver` / `sala.py assar 2048 110`: prévia / modelo e luz da sala de duelo
- `castelo.py ver ponte,patio,salao,ar,torre 32` / `castelo.py assar 2048 72`: o mesmo para o castelo
- `ceu.py`: céu, lua e montanhas

As saídas de `assar` ficam em `out/`; copie os `.bin` e as luzes `.webp` para `../mundos/`.
