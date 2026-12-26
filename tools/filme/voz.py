import asyncio, json, os, sys
import av, edge_tts
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
FALAS = [
    "Este é o Aprumo: o seu closet, pronto para montar o look do dia.",
    "Aqui estão os ternos, as camisas e os sapatos que você já tem.",
    "Toque numa peça, e ela sai do cabide. Toque em Vestir, e ela vai para o manequim, que tem a sua altura.",
    "Troque a camisa ou a calça sem mexer no resto, e gire para ver de todos os lados.",
    "Chegue perto da gola, do tecido e do punho.",
    "Ao lado, a formalidade do look. E um aviso, quando duas peças não combinam.",
    "Está sem ideia? Escreva a ocasião, e o Aprumo monta um look com as suas roupas.",
    "Gostou? Salve, e vista de novo quando quiser.",
    "Aprumo. Veja o look pronto, antes de vestir.",
]


async def uma(i, t):
    f = os.path.join(D, f'v{i}.mp3')
    await edge_tts.Communicate(t, 'pt-BR-FranciscaNeural', rate='-3%').save(f)
    c = av.open(f); r = av.AudioResampler('flt', 'mono', 48000); p = []
    for q in c.decode(audio=0):
        p += [x.to_ndarray()[0] for x in r.resample(q)]
    a = np.concatenate(p); v = np.where(np.abs(a) > .012)[0]; a = a[max(0, v[0] - 1500):v[-1] + 4500]
    np.save(os.path.join(D, f'v{i}.npy'), a); return {'t': t, 'd': round(len(a) / 48000, 3)}


async def tudo():
    r = await asyncio.gather(*[uma(i, t) for i, t in enumerate(FALAS)])
    json.dump(r, open(os.path.join(D, 'falas.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print([x['d'] for x in r], sum(x['d'] for x in r))
asyncio.run(tudo())
