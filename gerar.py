"""Desenha as peças animadas do perfil (arte/*.svg). Só biblioteca padrão.

python3 gerar.py            tudo
python3 gerar.py grafico    só o gráfico de contribuições (é o que a Action roda)
"""
import datetime, json, os, pathlib, random, sys, urllib.request

AQUI = pathlib.Path(__file__).parent
ARTE = AQUI / 'arte'
TEMAS = {
    'claro': dict(tinta='#1f2328', suave='#59636e', fraco='#d1d9e0', fundo='#f6f8fa', cor='#e0410b'),
    'escuro': dict(tinta='#f0f6fc', suave='#9198a1', fraco='#3d444d', fundo='#151b23', cor='#ff6a3d'),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
LETRAS = {
    'Y': '10001 10001 01010 00100 00100 00100 00100', 'A': '01110 10001 10001 11111 10001 10001 10001',
    'N': '10001 11001 10101 10101 10011 10001 10001', 'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100', 'O': '01110 10001 10001 10001 10001 10001 01110',
}


def svg(nome, tema, larg, alt, titulo, css, corpo):
    t = TEMAS[tema]
    (ARTE / f'{nome}-{tema}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {larg} {alt}" width="{larg}" height="{alt}" role="img"><title>{titulo}</title>'
        f'<style>.z{{font-family:{SANS}}}.m{{font-family:{MONO}}}text{{white-space:pre;fill:{t["tinta"]}}}.s{{fill:{t["suave"]}}}.c{{fill:{t["cor"]}}}{css}'
        f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{corpo}</svg>\n', encoding='utf-8')


# ---------- abertura: os mesmos pontos viram nome, tabela, código e interface ----------
def palavra(txt, col, lin):
    return [(col + i * 6 + x, lin + y) for i, l in enumerate(txt) for y, f in enumerate(LETRAS[l].split()) for x, b in enumerate(f) if b == '1'], col + len(txt) * 6


def cena_nome(C, R):
    if C > 50:
        a, c = palavra('YAN', 0, 3)
        b, c = palavra('SANTOS', c + 3, 3)
        return a + b, [(c, 9)]
    a, _ = palavra('YAN', 0, 0)
    b, c = palavra('SANTOS', 0, 9)
    return a + b, [(c, 15)]


def cena_tabela(C, R):
    n = 5 if C > 50 else 3
    passo = (C + 3) // n
    larg = passo - 3
    alea = random.Random(4)
    linhas = range(3, R, 2)
    return ([(k * passo + x, y) for y in linhas for k in range(n) for x in range(alea.randint(max(2, larg - 5), larg))],
            [(k * passo + x, 0) for k in range(n) for x in range(larg)])


def cena_codigo(C, R):
    # (recuo, [(tamanho, destaque?)...])
    longo = [(0, [(6, 1), (11, 0), (4, 0)]), (3, [(9, 0), (2, 1), (14, 0)]), (3, [(4, 1), (12, 0), (8, 0)]), (6, [(13, 0), (5, 1), (9, 0), (6, 0)]),
             (6, [(8, 0), (16, 0)]), (3, [(6, 1), (10, 0), (5, 0)]), (0, [(7, 1), (4, 0)])]
    curto = [(0, [(5, 1), (9, 0), (4, 0)]), (2, [(7, 0), (2, 1), (10, 0)]), (2, [(4, 1), (12, 0)]), (4, [(9, 0), (4, 1), (8, 0)]),
             (4, [(6, 0), (13, 0)]), (4, [(11, 0), (5, 0)]), (2, [(5, 1), (8, 0)]), (0, [(6, 1), (3, 0)])]
    nor, des = [], []
    for y, (c, partes) in enumerate(longo if C > 50 else curto):
        for tam, d in partes:
            (des if d else nor).extend((c + x, y * 2) for x in range(tam))
            c += tam + 2
    return nor, des


def cena_tela(C, R):
    L = C - 1
    nor = [(x, y) for x in range(L + 1) for y in (0, R - 1)] + [(x, y) for x in (0, L) for y in range(1, R - 1)]
    lado = 11 if C > 50 else 0
    if lado:
        nor += [(3 + x, y) for y, w in ((3, 6), (5, 4), (7, 5), (9, 3)) for x in range(w)]
        nor += [(lado + 2, y) for y in range(1, R - 1)]
    alturas = [2, 3, 3, 5, 4, 6, 5, 7, 8] if C > 50 else [3, 5, 4, 7, 6, 9]
    ini = lado + 7 if lado else 5
    passo = 4 if C > 50 else 5
    return nor, [(ini + k * passo, R - 3 - y) for k, h in enumerate(alturas) for y in range(h)]


def abertura(tema, estreito=False):
    C, R, p, r = (37, 16, 10.6, 3.7) if estreito else (59, 13, 14, 4.7)
    larg = 400 if estreito else 840
    mx = (larg - (C - 1) * p) / 2
    my = 12
    cenas = [f(C, R) for f in (cena_nome, cena_tabela, cena_codigo, cena_tela)]
    T, N = 20, len(cenas)
    alea = random.Random(11)
    css, corpo, k = [], [], 0
    for grupo in (0, 1):
        q = max(len(c[grupo]) for c in cenas)
        listas = []
        for c in cenas:
            pts = sorted(set(c[grupo]))
            # quem sobra se deita sobre outro ponto, sem aparecer
            if len(pts) == 1:
                pts = pts * q
            else:
                pts = sorted(pts + [pts[int(i * len(pts) / (q - len(pts)))] for i in range(q - len(pts))])
            listas.append(pts)
        for i in range(q):
            pos = [(round(mx + l[i][0] * p, 1), round(my + l[i][1] * p, 1)) for l in listas]
            # empilhados no ponto final, só o primeiro tem o tamanho cheio: a borda não engrossa
            tam_p = lambda n: ' scale(.7)' if grupo and n == 0 and i else ''
            quadros = []
            for n in range(N):
                atraso = pos[n][0] / larg * 2.2 + alea.random() * 1.2
                sai = (n + 1) * 100 / N - 7.5 + atraso
                a, b = pos[n], pos[(n + 1) % N]
                if n == 0:
                    quadros.append(f'0%{{transform:translate({a[0]}px,{a[1]}px){tam_p(0)}}}')
                quadros.append(f'{sai:.1f}%{{transform:translate({a[0]}px,{a[1]}px){tam_p(n)};animation-timing-function:cubic-bezier(.6,0,.2,1)}}')
                quadros.append(f'{min(sai + 4, 100):.1f}%{{transform:translate({b[0]}px,{b[1]}px){tam_p((n + 1) % N)}}}')
            css.append(f'@keyframes k{k}{{{"".join(quadros)}}}')
            corpo.append(f'<circle r="{r}" transform="translate({pos[0][0]} {pos[0][1]}){tam_p(0)}" style="animation-name:k{k}" fill="{TEMAS[tema]["cor" if grupo else "tinta"]}"/>')
            k += 1
    alt = round(my * 2 + (R - 1) * p + (46 if estreito else 50))
    base = alt - 10
    legendas = ['Desenvolvedor full stack', 'do banco de dados', 'ao código', 'e à interface.']
    tam = 21 if estreito else 24
    ini = mx - r
    passo = 100 / N
    for n, l in enumerate(legendas):
        a, b = n * passo, (n + 1) * passo
        if n == 0:
            q = f'0%,{b - 4:.1f}%{{opacity:1}}{b - 2.5:.1f}%,97.5%{{opacity:0}}100%{{opacity:1}}'
        else:
            q = f'0%,{a - 2.5:.1f}%{{opacity:0}}{a:.1f}%,{b - 4:.1f}%{{opacity:1}}{b - 2.5:.1f}%,100%{{opacity:0}}'
        css.append(f'@keyframes l{n}{{{q}}}')
        corpo.append(f'<text class="z" x="{ini:.1f}" y="{base}" font-size="{tam}" font-weight="{600 if n == 0 else 400}" opacity="{1 if n == 0 else 0}" style="animation:l{n} {T}s linear infinite">{l}</text>')
    css.insert(0, f'circle{{animation-duration:{T}s;animation-iteration-count:infinite}}')
    svg('abertura-estreita' if estreito else 'abertura', tema, larg, alt, 'Yan Santos, desenvolvedor full stack: do banco de dados ao código e à interface', ''.join(css), ''.join(corpo))


# ---------- projetos ----------
def cartao(nome, tema, titulo, linhas, pilha, css, cena):
    t = TEMAS[tema]
    c = [f'<rect width="412" height="348" rx="14" fill="{t["fundo"]}"/>', cena,
         f'<text class="z" x="24" y="246" font-size="22" font-weight="700">{titulo}</text>']
    for i, l in enumerate(linhas):
        c.append(f'<text class="z" x="24" y="{273 + i * 21}" font-size="15">{l}</text>')
    c.append(f'<text class="z s" x="24" y="325" font-size="13.5">{pilha}</text>')
    svg(nome, tema, 412, 348, f'{titulo}: {" ".join(linhas)}', css, ''.join(c))


def digitado(ident, x, y, txt, tam, ini, fim, some, T, classe='m'):
    """Texto que aparece letra a letra, por uma máscara que anda aos passos."""
    larg = len(txt) * tam * .602 + 2
    css = (f'@keyframes {ident}{{0%,{ini}%{{transform:scaleX(0);animation-timing-function:steps({len(txt)})}}{fim}%,{some}%{{transform:scaleX(1);animation-timing-function:step-end}}{some + .1:.1f}%,100%{{transform:scaleX(0)}}}}'
           f'.{ident}{{animation:{ident} {T}s infinite;transform-origin:{x}px 0}}')
    corpo = (f'<clipPath id="r{ident}"><rect class="{ident}" x="{x}" y="{y - tam * 1.1:.1f}" width="{larg:.1f}" height="{tam * 1.5:.1f}"/></clipPath>'
             f'<g clip-path="url(#r{ident})"><text class="{classe}" x="{x}" y="{y}" font-size="{tam}" textLength="{len(txt) * tam * .602:.1f}">{txt}</text></g>')
    return css, corpo


def relatai(tema):
    t, T = TEMAS[tema], 12
    css, corpo = digitado('p', 24, 44, 'vendas por mês, em barras', 16, 2, 20, 95, T)
    corpo += f'<path d="M24 62H388" stroke="{t["fraco"]}"/>'
    alturas = [3, 4, 3, 5, 6, 5, 7, 6, 8, 9, 8, 10]
    for k, h in enumerate(alturas):
        x = 31 + k * 31.8
        for y in range(h):
            ini = 23 + k * 1.3 + y * .7
            n = f'b{k}_{y}'
            css += f'@keyframes {n}{{0%,{ini:.1f}%{{opacity:0;transform:translateY(-14px)}}{ini + 2.5:.1f}%,94%{{opacity:1;transform:none}}96%,100%{{opacity:0;transform:none}}}}.{n}{{animation:{n} {T}s infinite}}'
            corpo += f'<circle class="{n}" cx="{x:.1f}" cy="{198 - y * 12.2:.1f}" r="4.6" fill="{t["cor"] if h == 10 else t["tinta"]}"/>'
    cartao('relatai', tema, 'RelatAI', ['Relatórios sobre bancos SQL: a IA monta', 'a partir de um pedido em português.'],
           'Python, FastAPI, React, PostgreSQL, Docker', css, corpo)


def studio(tema):
    t, T = TEMAS[tema], 12
    linhas = ['Definir Numero nTotal;', 'nTotal = 0', 'Se (nTotal = 0)', '  Mensagem(Retorna, "Sem registros");']
    css = corpo = ''
    ini = 2
    for i, l in enumerate(linhas):
        fim = ini + len(l) * .42
        a, b = digitado(f'd{i}', 50, 44 + i * 30, l, 15, round(ini, 1), round(fim, 1), 95, T)
        css, corpo = css + a, corpo + b + f'<text class="m s" x="24" y="{44 + i * 30}" font-size="15">{i + 1}</text>'
        ini = fim + 1
    x = 50 + 10 * 15 * .602
    onda = 'M50 81' + ''.join(f'q2.5 {-4 if j % 2 else 4} 5 0' for j in range(18))
    css += ('@keyframes o{0%,48%{opacity:0}49%,64%{opacity:1}65%,100%{opacity:0}}.o{animation:o 12s infinite}'
            '@keyframes v{0%,64%{opacity:0}65%,95%{opacity:1}95.1%,100%{opacity:0}}.v{animation:v 12s infinite}'
            '@keyframes e{0%,49%{opacity:0}51%,64%{opacity:1}65%,100%{opacity:0}}.e{animation:e 12s infinite}'
            '@keyframes g{0%,66%{opacity:0;transform:translateY(5px)}69%,94%{opacity:1;transform:none}96%,100%{opacity:0;transform:none}}.g{animation:g 12s infinite}')
    corpo += (f'<path class="o" d="{onda}" fill="none" stroke="{t["cor"]}" stroke-width="1.8" opacity="0"/>'
              f'<text class="m c v" x="{x:.1f}" y="74" font-size="15" font-weight="700">;</text>'
              f'<path d="M24 164H388" stroke="{t["fraco"]}"/>'
              f'<g class="e" opacity="0"><circle cx="30" cy="189" r="4.6" fill="{t["cor"]}"/><text class="z" x="44" y="194" font-size="15">Falta ponto e vírgula na linha 2</text></g>'
              f'<g class="g"><path d="M25 189l4 4 8-9" fill="none" stroke="{t["tinta"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><text class="z" x="44" y="194" font-size="15">Regra conferida, sem erros</text></g>')
    cartao('senior-studio', tema, 'Senior Studio', ['IDE de desktop para o Senior HCM, com', 'o Claude Code por um servidor MCP próprio.'],
           'TypeScript, Node.js, Python, Electron', css, corpo)


# ---------- ferramentas ----------
def ferramentas(tema, estreito=False):
    icones = json.loads((AQUI / 'icones.json').read_text())
    cols = 5 if estreito else 10
    larg = 400 if estreito else 840
    cel, esc, tam = larg / cols, (1.25 if estreito else 1.35), (13 if estreito else 13.5)
    altl = 84
    n = len(icones)
    css = (f'@keyframes i{{0%,7%,100%{{fill:{TEMAS[tema]["tinta"]};transform:none}}3%{{fill:{TEMAS[tema]["cor"]};transform:translateY(-5px)}}}}.i{{animation:i 10s ease-in-out infinite}}')
    corpo = ''
    for k, (nome, d) in enumerate(icones.items()):
        x, y = (k % cols + .5) * cel, (k // cols) * altl + 14
        corpo += (f'<g transform="translate({x - 12 * esc:.1f} {y}) scale({esc})"><path class="i" style="animation-delay:{k * .32:.2f}s" fill="{TEMAS[tema]["tinta"]}" d="{d}"/></g>'
                  f'<text class="z s" x="{x:.1f}" y="{y + 24 * esc + 21:.1f}" font-size="{tam}" text-anchor="middle">{nome}</text>')
    svg('ferramentas-estreita' if estreito else 'ferramentas', tema, larg, altl * ((n + cols - 1) // cols) + 2, 'Ferramentas: ' + ', '.join(icones), css, corpo)


# ---------- contribuições ----------
MESES = 'jan fev mar abr mai jun jul ago set out nov dez'.split()


def dias_de_contribuicao():
    q = '{user(login:"yanlpsantos"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(),
                                 {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'User-Agent': 'perfil'})
    r = json.load(urllib.request.urlopen(req, timeout=30))
    return [(d['date'], d['contributionCount']) for s in r['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for d in s['contributionDays']]


def grafico(tema, dias, estreito=False):
    t = TEMAS[tema]
    qtd = 45 if estreito else 90
    dias = dias[-qtd:]
    larg = 400 if estreito else 840
    p = (larg - 8) / qtd
    r = p * .34
    total, topo = sum(n for _, n in dias), max(n for _, n in dias) or 1
    maxl = 13
    base = 58 + maxl * p + 6
    tam = 17 if estreito else 20
    T = 14
    css, corpo = '', f'<text class="z" x="4" y="22" font-size="{tam}"><tspan font-weight="700">{total}</tspan> contribuições em {qtd} dias</text>'
    pico = max(range(len(dias)), key=lambda i: dias[i][1])
    for i, (data, n) in enumerate(dias):
        x = 4 + (i + .5) * p
        h = -(-n * maxl // topo)
        cor = t['cor'] if i == pico and n else t['tinta']
        ini = i / qtd * 14
        corpo += f'<circle cx="{x:.1f}" cy="{base:.1f}" r="{r:.1f}" fill="{t["fraco"]}"/>'
        if h:
            css += f'@keyframes c{i}{{0%{{clip-path:inset(100% 0 0 0)}}{ini + .1:.1f}%{{clip-path:inset(100% 0 0 0);animation-timing-function:cubic-bezier(.2,.7,.2,1)}}{ini + 9:.1f}%,97%{{clip-path:inset(0);opacity:1}}100%{{clip-path:inset(0);opacity:0}}}}.c{i}{{animation:c{i} {T}s infinite}}'
            corpo += f'<g class="c{i}" fill="{cor}">' + ''.join(f'<circle cx="{x:.1f}" cy="{base - y * p:.1f}" r="{r:.1f}"/>' for y in range(h)) + '</g>'
        ano, mes, dia = map(int, data.split('-'))
        if dia == 1:
            corpo += f'<text class="z s" x="{x - r:.1f}" y="{base + 26:.1f}" font-size="14">{MESES[mes - 1]}</text>'
    if dias[pico][1]:
        d = datetime.date.fromisoformat(dias[pico][0])
        x = 4 + (pico + .5) * p
        fim = x > larg * .5
        corpo += f'<text class="z c" x="{x + (r if fim else -r):.1f}" y="{base - (maxl - 1) * p - 14:.1f}" font-size="14" text-anchor="{"end" if fim else "start"}">{dias[pico][1]} em {d.day} de {MESES[d.month - 1]}</text>'
    svg('contribuicoes-estreita' if estreito else 'contribuicoes', tema, larg, round(base + 36), f'{total} contribuições em {qtd} dias', css, corpo)


if __name__ == '__main__':
    ARTE.mkdir(exist_ok=True)
    so_grafico = sys.argv[1:] == ['grafico']
    dias = dias_de_contribuicao()
    for tema in TEMAS:
        for e in (False, True):
            grafico(tema, dias, e)
            if not so_grafico:
                abertura(tema, e)
                ferramentas(tema, e)
        if not so_grafico:
            relatai(tema)
            studio(tema)
