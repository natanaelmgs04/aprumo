# Aprumo

Um armário digital em 3D para roupas formais. Você escolhe as peças no closet, o manequim se veste, e dá para ver o look pronto antes de vestir.

**[Abrir o Aprumo](https://natanaelmgs04.github.io/aprumo/)** · **[Ver o filme (48 s)](https://natanaelmgs04.github.io/aprumo/filme/aprumo.mp4)**

[![Aprumo](public/filme/capa.jpg)](https://natanaelmgs04.github.io/aprumo/)

## O que tem dentro

- **Closet em 3D:** 5 ternos e costumes, 9 camisas, 2 pares de sapatos, relógio e abotoaduras. Tocar numa peça tira o cabide da arara.
- **Manequim que se veste:** paletó, calça, colete e camisa são peças separadas, com aproximações de gola, punho, tecido e sapato.
- **Avaliação do look:** formalidade, ocasião e avisos como "listra com príncipe de gales é estampa sobre estampa".
- **Sugestão por ocasião:** escreva "casamento de dia" e receba um look das próprias peças, com o motivo.
- **Looks salvos**, com foto do manequim vestido.
- **Vidro líquido** desenhado em WebGL, com refração da cena de trás, e uma abertura que se conta no scroll.

## Rodar no computador

Precisa do Node.js 24 ou mais novo.

```
npm install
npm start
```

No Windows, dá para abrir sem terminal: dois cliques em `Criar atalho na Área de Trabalho.bat` põem o ícone do Aprumo na área de trabalho. Por ele, o app abre em http://localhost:4322.

Com `npm start`, abre em http://localhost:4173. Os looks ficam em `dados/aprumo.db`, só nesse computador.

- `npm run celular` abre também para aparelhos na mesma rede Wi-Fi. Qualquer pessoa nessa rede consegue ver e apagar os looks.
- `npm test` confere catálogo, regras, sugestões e looks salvos.
- `npm run publicar` monta em `dist/` a versão sem servidor, a que está no ar. Nela, os looks ficam no navegador de cada visitante.

### Sugestão com Gemini (opcional)

Copie `.env.example` para `.env` e ponha a sua `GEMINI_API_KEY`. Vão para o Google só o texto da ocasião, a lista de peças e o look atual. Sem chave, ou se a IA falhar, valem as regras do próprio app. A versão no ar usa só as regras.

## Como foi feito

- **App:** Node, Express 5, SQLite, JavaScript puro e Three.js.
- **Roupas:** modeladas por código no Blender, com simulação de tecido (`blender/`). O corpo do manequim parte da base do MakeHuman/MPFB.
- **Closet, cabides, relógio e abotoaduras:** modelados no 3D Builds, do Claude (`public/solidos/`).
- **Filme:** gravado quadro a quadro dentro do próprio app, com narração sintética (`tools/filme/`).

Código, modelos e filme foram feitos com o Claude Code.

<details>
<summary>Refazer as roupas e o filme</summary>

Ponha o Blender em `.blender/bl/` (ou aponte `APRUMO_BLENDER` para outra pasta) e o pacote do MPFB em `.blender/mpfb.zip`.

- `python tools/bl.py blender/instalar.py x` instala o MPFB e `python tools/bl.py blender/corpo.py x` cria o manequim.
- `bash tools/roupas.sh` refaz as roupas. Depois, `python tools/bl.py blender/conferir.py x` confere se alguma peça fura outra.
- `python tools/bl.py blender/leves.py x` refaz as versões leves do cabideiro. Ele também simplifica de novo os dois cabides, então rode-o com os originais em `public/solidos/`.
- `python tools/bl.py blender/pulseira.py x` molda a pulseira no pulso.
- Miniaturas: `GERAR=1 npm start` e abra `/miniaturas.html`.

Filme:

1. `python tools/filme/voz.py` grava a narração com o serviço de voz da Microsoft, pela internet (`pip install edge-tts av numpy pillow`).
2. `python tools/filme/recebe.py PASTA` espera os quadros.
3. Numa janela de exatamente 1280 × 720 em `http://127.0.0.1:4173`, rode no console: `const m = await import('http://127.0.0.1:4199/gravar.js'); await m.grava({ falas: await (await fetch('http://127.0.0.1:4199/falas.json')).json() })`
4. `python tools/filme/montar.py PASTA` junta tudo.

</details>
