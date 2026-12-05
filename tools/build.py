"""Gera index.html (o simulado) a partir de data/<assunto>.json e tools/template.html.

Uso, na raiz do repositório:  python3 tools/build.py

Cada arquivo em data/ é um assunto:
  {"assunto", "category", "prefixo", "fonte", "questoes": [
     {"s": subtema, "d": "B|I|A", "q": enunciado, "a": [5 alternativas],
      "j": [5 justificativas], "c": índice da correta, "p": ponto-chave,
      "t": tabela opcional {"headers", "rows"}, "ficha": caderno de erros}
  ]}

O script converte para o formato do motor (o mesmo do vat2-simulados),
distribui a letra do gabarito entre A e E (só muda a ordem, nunca o texto)
e numera as questões. O motor ainda embaralha as alternativas a cada tentativa.
"""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LETRAS = 'ABCDE'
DIF = {'B': 'Básica', 'I': 'Intermediária', 'A': 'Avançada'}
NOME = 'Introdução à Economia'
STORAGE = 'intro-economia'
# Cada prova tem seus arquivos; os novos vêm sempre depois, para não mudar a letra das questões antigas.
# A primeira prova da lista mantém o armazenamento antigo do navegador (o progresso não se perde).
PROVAS = [
    {'id': '2', 'titulo': 'Prova 2', 'sub': 'Microeconomia: consumo e firma',
     'arquivos': ['consumo', 'producao', 'custos', 'lucro', 'consumo-b', 'producao-b', 'custos-b', 'lucro-b']},
    {'id': '3', 'titulo': 'Prova 3', 'sub': 'Macroeconomia: fluxo circular e agregados',
     'arquivos': ['p3-fluxo', 'p3-realnominal', 'p3-agregados', 'p3-invpoup']},
]
ORDEM = [(a, p['id']) for p in PROVAS for a in p['arquivos']]
_fig = os.path.join(RAIZ, 'data', 'p3-figuras.json')
FIGURAS = json.load(open(_fig, encoding='utf-8')) if os.path.exists(_fig) else {}


ROM = ['I', 'II', 'III', 'IV', 'V']


def _rotulo(verd, n):
    """Texto da alternativa para o conjunto de afirmativas verdadeiras."""
    vs = [ROM[i] for i in range(n) if verd[i]]
    if len(vs) == n:
        return 'Todas as afirmativas são verdadeiras.'
    if not vs:
        return 'Nenhuma afirmativa é verdadeira.'
    if n == 3:
        return ('Apenas ' + vs[0] + ' está correta.') if len(vs) == 1 else ('Apenas ' + ' e '.join(vs) + ' estão corretas.')
    return (', '.join(vs[:-1]) + ' e ' + vs[-1] + '.') if len(vs) > 1 else ('Apenas a ' + vs[0] + '.')


def expandir(q):
    """Monta alternativas e justificativas de questões de afirmativas (campo v) e de ISTO PORQUE (campo ip)."""
    if 'v' in q:
        v, ex, n = q['v'], q['ex'], len(q['v'])
        import itertools
        todos = [list(t) for t in itertools.product([True, False], repeat=n) if any(t)]
        # distratores preferidos: os conjuntos que diferem em uma afirmativa, depois os demais
        todos.sort(key=lambda t: (sum(a != b for a, b in zip(t, v)), -sum(t)))
        cands = [t for t in todos if t != v][:4]
        opcoes = [v] + cands
        a, j = [], []
        resumo = ' '.join(f"{ROM[i]} ({'V' if v[i] else 'F'}): {ex[i]}" for i in range(n))
        for t in opcoes:
            a.append(_rotulo(t, n))
            if t == v:
                j.append(resumo)
            else:
                erros = [i for i in range(n) if t[i] != v[i]]
                partes = []
                for i in erros:
                    partes.append(f"inclui a {ROM[i]}, que é falsa ({ex[i]})" if t[i] else f"deixa de fora a {ROM[i]}, que é verdadeira ({ex[i]})")
                j.append('Esta opção ' + '; e '.join(partes) + '.')
        q = dict(q, a=a, j=j, c=0)
    elif 'ip' in q:
        v1, v2, comp = q['ip']
        e1, e2 = q['ex']
        a = ['As duas são verdadeiras e se complementam.', 'As duas são verdadeiras, mas não se complementam.',
             'A primeira é verdadeira e a segunda é falsa.', 'A primeira é falsa e a segunda é verdadeira.', 'As duas são falsas.']
        certo = 0 if (v1 and v2 and comp) else 1 if (v1 and v2) else 2 if v1 else 3 if v2 else 4
        expl = f"1ª ({'V' if v1 else 'F'}): {e1} 2ª ({'V' if v2 else 'F'}): {e2}"
        if v1 and v2:
            expl += ' A segunda ' + ('explica a primeira.' if comp else 'não é o motivo da primeira.')
        j = []
        for k in range(5):
            if k == certo:
                j.append(expl)
            else:
                f1 = k in (0, 1, 2); f2 = k in (0, 1, 3)
                motivo = []
                if f1 != v1: motivo.append(f"a primeira é {'verdadeira' if v1 else 'falsa'}")
                if f2 != v2: motivo.append(f"a segunda é {'verdadeira' if v2 else 'falsa'}")
                if not motivo: motivo.append('a segunda ' + ('explica, sim, a primeira' if comp else 'não justifica a primeira'))
                j.append('Na verdade, ' + ' e '.join(motivo) + '.')
        q = dict(q, a=[a[certo]] + [a[k] for k in range(5) if k != certo], j=[j[certo]] + [j[k] for k in range(5) if k != certo], c=0)
    return q


def converter(q, codigo, d):
    q = expandir(q)
    c = q['c']
    def rotulo(k):
        if k == c:
            return 'CORRETA. '
        # em "marque a INCORRETA/ERRADA", a alternativa que não é resposta é uma frase verdadeira
        return 'Não é a resposta. ' if q['j'][k].startswith('Verdadeira') else 'Incorreta. '
    opts = [{'letter': LETRAS[k], 'text': q['a'][k].strip(), 'rationale': rotulo(k) + q['j'][k].strip()}
            for k in range(5)]
    saida = {
        'code': codigo, 'assunto': d['assunto'], 'category': d['category'],
        'subcategory': q['s'], 'difficulty': DIF[q['d']], 'origem': 'nova',
        'sourceLabel': d['fonte'], 'prompt': q['q'].strip(), 'options': opts,
        'correctLetter': LETRAS[c], 'clinicalPointers': q['p'], 'revisada': True,
    }
    if q.get('t'):
        saida['visual'] = {'type': 'table', 'headers': q['t']['headers'], 'rows': q['t']['rows']}
    if q.get('fig'):
        f = FIGURAS[q['fig']]
        saida['visual'] = {'type': 'svg', 'svg': f['svg'], 'caption': f['caption']}
    if q.get('ficha'):
        f = dict(q['ficha'])
        f['topicos'] = [dict(t, sub=t.get('sub', [])) for t in f['topicos']]
        f.setdefault('fonte', d['fonte'])
        saida['ficha'] = f
    return saida


def main():
    banco = []
    for nome, prova in ORDEM:
        caminho = os.path.join(RAIZ, 'data', nome + '.json')
        if not os.path.exists(caminho):
            print(f"{nome}.json: ainda não existe"); continue
        d = json.load(open(caminho, encoding='utf-8'))
        for n, q in enumerate(d['questoes'], d.get('inicio', 1)):
            q = expandir(q)
            assert len(q['a']) == 5 and len(q['j']) == 5, f"{d['prefixo']}-{n:02d}: precisa de 5 alternativas"
            banco.append(dict(converter(q, f"{d['prefixo']}-{n:02d}", d), prova=prova))
        print(f"{nome}.json: {len(d['questoes'])} questões ({d['category']})")

    # distribui o gabarito entre A-E: troca só a posição das alternativas
    for i, q in enumerate(banco):
        alvo = LETRAS[(i * 3 + 1) % 5]
        o = q['options']
        correta = o.pop(LETRAS.index(q['correctLetter']))
        o.insert(LETRAS.index(alvo), correta)
        for k, x in enumerate(o):
            x['letter'] = LETRAS[k]
        q['correctLetter'] = alvo

    for i, q in enumerate(banco, 1):
        q['id'] = i

    ordem = ['id', 'code', 'prova', 'assunto', 'category', 'subcategory', 'difficulty', 'origem',
             'sourceLabel', 'prompt', 'visual', 'options', 'correctLetter', 'clinicalPointers',
             'ficha', 'revisada']
    banco = [{k: q[k] for k in ordem if k in q} for q in banco]
    json.dump(banco, open(os.path.join(RAIZ, 'data', 'questoes.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    tpl = open(os.path.join(RAIZ, 'tools', 'template.html'), encoding='utf-8').read()
    pagina = (tpl.replace('estilo ENAMED/residência', 'no estilo das provas da disciplina')
                 .replace('SIMULADO DE FARMACOLOGIA CLÍNICA', 'SIMULADO DE ' + NOME.upper())
                 .replace('{{PROVAS}}', json.dumps([{k: p[k] for k in ('id', 'titulo', 'sub')} for p in PROVAS], ensure_ascii=False))
                 .replace('{{NOME}}', NOME).replace('{{STORAGE}}', STORAGE)
                 .replace('{{BANCO}}', json.dumps(banco, ensure_ascii=False, indent=1)))
    open(os.path.join(RAIZ, 'index.html'), 'w', encoding='utf-8').write(pagina)

    letras = {}
    for q in banco:
        letras[q['correctLetter']] = letras.get(q['correctLetter'], 0) + 1
    print(f"\nindex.html gerado: {len(banco)} questões, gabarito {dict(sorted(letras.items()))}")


if __name__ == '__main__':
    main()
