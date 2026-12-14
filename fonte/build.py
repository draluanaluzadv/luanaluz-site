import re, json, glob, os, html
import markdown

DOMAIN = "https://luanaluz.adv.br"
WA = "https://wa.me/5521991148753"
NOME = "Luana Luz Advocacia Previdenciária"
TODAY_ISO = "2026-12-10"
TODAY = "10 de dezembro de 2026"

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="style.css">\n<link rel="icon" href="favicon.png" type="image/png">\n<link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700;900&family=Source+Sans+3:wght@400;500;600;700&display=swap" rel="stylesheet">'

NAV = f'''<header class="top">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Luana Luz Advocacia, início">
      <img src="logo.png" alt="Luana Luz Advocacia">
    </a>
    <nav aria-label="Principal">
      <a href="index.html#atuacao">Benefícios</a>
      <a href="orientacao.html">Orientação</a>
      <a href="como-funciona.html">Como funciona</a>
      <a href="sobre.html">Sobre</a>
      <a href="artigos.html">Conteúdo</a>
      <a class="btn" href="{WA}">WhatsApp</a>
    </nav>
  </div>
</header>'''

FOOTER = f'''<footer>
  <div class="wrap">
    <img src="mono.png" alt="" style="height:64px;width:auto;margin-bottom:10px;display:block">
    <p><b>Luana Luz Sociedade Individual de Advocacia</b> · OAB/RJ 204.245</p>
    <p class="fnav"><a href="index.html#atuacao">Benefícios</a> · <a href="orientacao.html">Orientação inicial</a> · <a href="como-funciona.html">Como funciona</a> · <a href="sobre.html">Sobre</a> · <a href="artigos.html">Conteúdo</a></p>
    <p>Este site tem caráter exclusivamente informativo, em conformidade com o Código de Ética e Disciplina e o Provimento 205/2021 da OAB. O conteúdo não constitui consulta jurídica nem promessa de resultado. Cada caso exige análise individual.</p>
  </div>
</footer>'''

def head(title, desc, path, extra=""):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{DOMAIN}/{path}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
{FONTS}
{extra}
</head>
<body>'''

def cta(titulo="Quer que o seu caso seja analisado?", texto="A conversa inicial serve para entender a sua situação e indicar os caminhos possíveis."):
    return f'''<aside class="cta-box">
  <h2>{titulo}</h2>
  <p>{texto}</p>
  <a class="btn" href="{WA}">Contato pelo WhatsApp</a>
  <a class="btn ghost" href="orientacao.html">Fazer a orientação inicial</a>
</aside>'''

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

# ------------------------------------------------------------------ conteúdo (blog)
def read_posts():
    posts = []
    for f in sorted(glob.glob('conteudo/*.md')):
        raw = open(f, encoding='utf-8').read()
        m = re.match(r'---\n(.*?)\n---\n(.*)', raw, re.S)
        meta = dict(l.split(':', 1) for l in m.group(1).split('\n') if ':' in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = markdown.markdown(m.group(2), extensions=['extra'])
        posts.append(dict(slug=os.path.basename(f)[:-3], title=meta['titulo'], tag=meta['tag'],
                          desc=meta['descricao'], date=meta.get('data', TODAY_ISO), body=body))
    posts.sort(key=lambda p: p['date'], reverse=True)
    return posts

def fmt_date(iso):
    meses = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
    y, m, d = iso.split('-')
    return f"{int(d)} de {meses[int(m)-1]} de {y}"

POSTS = read_posts()

def cards(posts):
    return "\n".join(
        f'<article class="card" data-tag="{p["tag"]}"><p class="tag">{p["tag"]}</p><h3><a href="{p["slug"]}.html">{p["title"]}</a></h3><p>{p["desc"]}</p><a class="more" href="{p["slug"]}.html">Ler artigo</a></article>'
        for p in posts)

def post_page(p):
    extra = ld({
      "@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["desc"],
      "datePublished": p["date"], "dateModified": p["date"], "inLanguage": "pt-BR",
      "author": {"@type": "Person", "name": "Luana Rebeca Silva da Luz", "identifier": "OAB/RJ 204.245"},
      "publisher": {"@type": "LegalService", "name": NOME},
      "mainEntityOfPage": f"{DOMAIN}/{p['slug']}.html"})
    return head(p["title"] + " | " + NOME, p["desc"], p["slug"] + ".html", extra) + f'''
{NAV}
<main class="art">
  <div class="wrap narrow">
    <p class="crumb"><a href="artigos.html">Conteúdo</a> · {p["tag"]}</p>
    <h1>{p["title"]}</h1>
    <p class="meta">Por Dra. Luana Luz · OAB/RJ 204.245 · Publicado em {fmt_date(p["date"])}</p>
    <div class="prose">{p["body"]}</div>
    {cta()}
    <p class="note">Conteúdo informativo, sem caráter de consulta jurídica e sem promessa de resultado. As regras previdenciárias mudam com frequência. Última revisão: {fmt_date(p["date"])}.</p>
  </div>
</main>
{FOOTER}
</body>
</html>
'''

def list_page():
    tags = []
    for p in POSTS:
        if p["tag"] not in tags:
            tags.append(p["tag"])
    chips = '<button class="chip on" data-f="">Todos</button>' + "".join(f'<button class="chip" data-f="{t}">{t}</button>' for t in tags)
    js = '''<script>
document.querySelectorAll('.chip').forEach(function(b){b.addEventListener('click',function(){
  document.querySelectorAll('.chip').forEach(function(x){x.classList.remove('on')});b.classList.add('on');
  var f=b.getAttribute('data-f');
  document.querySelectorAll('.grid .card').forEach(function(c){c.style.display=(!f||c.getAttribute('data-tag')===f)?'':'none'});
});});
</script>'''
    return head("Conteúdo sobre direito previdenciário | " + NOME,
                "Artigos informativos sobre benefícios do INSS, BPC/LOAS, auxílio-acidente, aposentadorias e o que fazer diante de uma negativa.",
                "artigos.html") + f'''
{NAV}
<main class="art">
  <div class="wrap">
    <h1>Conteúdo</h1>
    <p class="sub">Artigos em linguagem simples sobre benefícios do INSS. Atualizados com frequência.</p>
    <div class="chips" role="group" aria-label="Filtrar por assunto">{chips}</div>
    <div class="grid">{cards(POSTS)}</div>
    {cta()}
  </div>
</main>
{FOOTER}
{js}
</body>
</html>
'''

# ------------------------------------------------------------------ páginas de benefício
BENEFICIOS = [
 dict(slug="bpc-loas", titulo="BPC/LOAS", h1="BPC/LOAS: benefício assistencial para pessoa com deficiência e idoso",
  desc="Como funciona o BPC/LOAS, quem pode pedir, a renda familiar de 1/4 do salário mínimo por pessoa, o CadÚnico e o que fazer se o INSS negar.",
  intro="O BPC/LOAS é um benefício assistencial de um salário mínimo por mês pago pelo INSS. Não exige contribuição à Previdência e é voltado a pessoas idosas ou com deficiência que não têm meios de se sustentar.",
  quem=["Pessoa idosa, com 65 anos ou mais.", "Pessoa com deficiência de qualquer idade, com impedimento de longo prazo de natureza física, mental, intelectual ou sensorial.", "Em ambos os casos, renda mensal por pessoa do grupo familiar igual ou menor que 1/4 do salário mínimo e inscrição atualizada no CadÚnico."],
  analise=["Quem compõe o grupo familiar e qual é a renda de cada pessoa.", "Se o CadÚnico está atualizado e correto.", "Nos casos de deficiência, o que mostram os laudos e como as avaliações médica e social foram feitas pelo INSS."],
  docs=["Identidade e CPF de todos os moradores da casa.", "Comprovante de residência.", "Comprovantes de renda, quando houver.", "CadÚnico atualizado.", "Laudos, exames e relatórios médicos recentes, nos casos de deficiência."],
  negado="Os motivos mais comuns são renda acima do limite, CadÚnico desatualizado e avaliação desfavorável da deficiência. Cabe recurso administrativo e, em muitos casos, ação nos Juizados Especiais Federais.",
  artigo="bpc-loas-requisitos-e-documentos", artigo_t="BPC/LOAS: quem tem direito, requisitos e documentos",
  faq=[("O BPC/LOAS é aposentadoria?", "Não. É um benefício assistencial, sem contribuição, e não dá direito a 13º salário nem a pensão por morte."),
       ("Quem recebe outro benefício da Previdência pode receber o BPC?", "Em regra, não. O BPC não pode ser acumulado com outro benefício da Previdência. Cada caso deve ser conferido."),
       ("O CadÚnico é obrigatório?", "Sim. A inscrição atualizada no Cadastro Único é exigida para o pedido, e os dados da família precisam estar corretos.")]),
 dict(slug="auxilio-por-incapacidade", titulo="Auxílio por incapacidade", h1="Auxílio por incapacidade temporária (antigo auxílio-doença)",
  desc="Como funciona o auxílio por incapacidade temporária: carência, qualidade de segurado, perícia do INSS, alta e o que fazer em caso de negativa.",
  intro="O auxílio por incapacidade temporária, conhecido como auxílio-doença, é pago a quem fica temporariamente sem condição de trabalhar por motivo de doença ou acidente, depois de avaliação médica do INSS.",
  quem=["Segurado do INSS que esteja incapaz para o trabalho que fazia por mais de 15 dias.", "Em regra, com 12 contribuições mensais de carência. Em caso de acidente e em algumas doenças previstas em lei, a carência é dispensada.", "Com qualidade de segurado em dia na data em que a incapacidade começou."],
  analise=["Quando a incapacidade começou e se o segurado mantinha a qualidade de segurado nessa data.", "Se laudos e exames descrevem a doença e a limitação para a atividade do trabalhador.", "O resultado da perícia do INSS e as razões da alta ou da negativa."],
  docs=["Documentos pessoais e CPF.", "Laudos, atestados, exames e receitas legíveis, com data e assinatura do médico.", "Carteira de trabalho e extrato do CNIS.", "Carta de indeferimento ou de cessação do INSS, se houver."],
  negado="A negativa costuma vir por perícia contrária, falta de carência ou perda da qualidade de segurado. É possível pedir reconsideração, recorrer ao CRPS ou discutir o caso na Justiça, observando os prazos.",
  artigo="beneficio-negado-pelo-inss-o-que-fazer", artigo_t="Benefício negado pelo INSS: o que fazer",
  faq=[("O que acontece quando a incapacidade vira permanente?", "Se a perícia concluir que a incapacidade é definitiva, o caso pode levar à aposentadoria por incapacidade permanente. A análise depende do histórico e dos laudos."),
       ("O INSS deu alta, mas ainda não consigo trabalhar. E agora?", "É possível pedir prorrogação ou reconsideração, ou discutir a alta na Justiça. Laudos atualizados fazem diferença."),
       ("Preciso de carência?", "Em regra, são 12 contribuições, com exceções para acidente e algumas doenças graves previstas em lei.")]),
 dict(slug="auxilio-acidente", titulo="Auxílio-acidente", h1="Auxílio-acidente: indenização por sequela depois de um acidente",
  desc="O auxílio-acidente é uma indenização mensal paga a quem fica com sequela após acidente. Veja quem pode pedir, valor, acúmulo com salário e documentos.",
  intro="O auxílio-acidente é uma indenização mensal do INSS para quem, depois de um acidente de qualquer natureza, fica com sequela que reduz a capacidade para o trabalho que fazia.",
  quem=["Segurado que sofreu acidente (de trabalho, de trânsito, doméstico ou de lazer) e ficou com sequela permanente.", "Valor de 50% do salário de benefício, sem exigência de carência.", "Por ter natureza indenizatória, pode ser recebido junto com o salário."],
  analise=["Se existe sequela consolidada e se ela reduz a capacidade para a atividade habitual.", "Se houve benefício por incapacidade antes e quando ele terminou.", "Se a categoria de segurado tem direito ao benefício."],
  docs=["Laudos, exames e relatórios que descrevam a lesão e a sequela.", "CAT (Comunicação de Acidente de Trabalho), quando for o caso.", "Cartas de concessão e cessação de benefício por incapacidade anterior.", "Carteira de trabalho e extrato do CNIS."],
  negado="Quando o INSS nega, a discussão costuma girar em torno de três pontos: o acidente, a sequela e a redução da capacidade. Cabe recurso e ação judicial.",
  artigo="auxilio-acidente-quem-tem-direito", artigo_t="Auxílio-acidente: o que é e quem pode receber",
  faq=[("Posso receber o auxílio-acidente e continuar trabalhando?", "Sim. Por ser indenização, ele pode ser recebido junto com o salário. A aposentadoria é a principal exceção."),
       ("O auxílio-acidente exige carência?", "Não. Não há número mínimo de contribuições, mas é preciso ser segurado na data do acidente."),
       ("Até quando ele é pago?", "Em regra, até a aposentadoria do segurado.")]),
 dict(slug="aposentadorias", titulo="Aposentadorias", h1="Aposentadorias: qual regra vale para o seu caso",
  desc="Aposentadoria por idade, por tempo de contribuição, especial e da pessoa com deficiência: como o CNIS e as regras de transição influenciam o seu pedido.",
  intro="Desde a reforma da Previdência (Emenda Constitucional 103/2019), o direito à aposentadoria depende da idade, do tempo de contribuição e da data em que a pessoa entrou no sistema. Muita gente tem mais de uma regra possível, e a diferença no valor pode ser grande.",
  quem=["Aposentadoria por idade, com idade mínima e tempo mínimo de contribuição.", "Regras de transição para quem já era segurado antes da reforma.", "Aposentadoria especial, para quem trabalhou exposto a agentes nocivos.", "Aposentadoria da pessoa com deficiência e da pessoa que trabalhou no campo."],
  analise=["O extrato CNIS: vínculos, contribuições e períodos que faltam ou estão errados.", "Se há tempo especial ou rural que ainda não foi reconhecido.", "Qual regra gera o melhor resultado e quando vale pedir."],
  docs=["Documento de identidade e CPF.", "Carteira de trabalho e carnês de contribuição.", "Extrato CNIS.", "PPP, LTCAT ou outros documentos de tempo especial, quando for o caso.", "Documentos que provem períodos de trabalho que não aparecem no CNIS."],
  negado="Muitas negativas acontecem porque o INSS não reconheceu períodos de trabalho. Esses períodos podem ser comprovados com documentos e, se preciso, discutidos na Justiça.",
  artigo="beneficio-negado-pelo-inss-o-que-fazer", artigo_t="Benefício negado pelo INSS: o que fazer",
  faq=[("Como saber quanto tempo de contribuição eu tenho?", "O primeiro passo é o extrato CNIS, que mostra vínculos e contribuições. Ele nem sempre está completo, por isso a conferência é importante."),
       ("Vale a pena esperar para me aposentar?", "Depende do caso. Em algumas situações esperar aumenta o valor, em outras não. A resposta vem da análise do seu histórico."),
       ("Trabalho informal conta?", "Pode contar, desde que exista prova do trabalho. Cada período é avaliado individualmente.")]),
 dict(slug="pensao-por-morte", titulo="Pensão por morte", h1="Pensão por morte: quem tem direito e como pedir",
  desc="Pensão por morte do INSS: quem são os dependentes, qualidade de segurado do falecido, prazos do pedido, documentos e o que fazer se for negada.",
  intro="A pensão por morte é paga aos dependentes de quem era segurado do INSS ou aposentado e faleceu. O prazo para pedir influencia a data em que o pagamento começa, por isso é importante agir cedo.",
  quem=["Cônjuge ou companheiro(a), com comprovação do casamento ou da união estável.", "Filhos menores de 21 anos, ou de qualquer idade se forem inválidos ou tiverem deficiência.", "Em alguns casos, pais e irmãos, quando dependiam economicamente do falecido.", "O falecido precisava ter qualidade de segurado ou ser aposentado na data do óbito."],
  analise=["Se o falecido tinha qualidade de segurado na data do óbito.", "Quem pode ser dependente e como provar a relação.", "Quanto tempo o benefício dura, o que varia conforme idade do dependente, tempo de casamento e contribuições."],
  docs=["Certidão de óbito.", "Documentos de identidade e CPF do falecido e dos dependentes.", "Certidão de casamento ou provas da união estável.", "Certidão de nascimento dos filhos.", "Documentos que comprovem a qualidade de segurado do falecido."],
  negado="As negativas costumam envolver a prova da união estável, a perda da qualidade de segurado e a dependência econômica. Cada ponto pode ser discutido com documentos e provas.",
  artigo="beneficio-negado-pelo-inss-o-que-fazer", artigo_t="Benefício negado pelo INSS: o que fazer",
  faq=[("Existe prazo para pedir a pensão por morte?", "Sim. Pedir dentro dos prazos legais garante o pagamento desde a data do óbito. Fora do prazo, o pagamento pode começar só na data do pedido."),
       ("Companheiro(a) tem direito?", "Pode ter, se a união estável for comprovada. Documentos e provas da convivência são importantes."),
       ("A pensão é vitalícia?", "Depende. A duração varia conforme a idade do cônjuge, o tempo de casamento ou união e as contribuições do falecido.")]),
 dict(slug="revisao-de-beneficio", titulo="Revisões e atrasados", h1="Revisão de benefício e cobrança de atrasados",
  desc="Revisão de aposentadoria e outros benefícios do INSS: quando o valor pode estar errado, prazo de 10 anos para pedir e cobrança de parcelas atrasadas.",
  intro="Muitos benefícios são concedidos com valor menor que o devido, por períodos de trabalho não contados ou erros de cálculo. A revisão serve para conferir o cálculo e, quando for o caso, cobrar as diferenças.",
  quem=["Quem recebe aposentadoria, pensão ou outro benefício e suspeita que o valor está baixo.", "Quem teve períodos de trabalho, especial ou rural, ignorados no cálculo.", "Quem tem parcelas atrasadas a receber depois de uma decisão favorável."],
  analise=["O processo de concessão e o cálculo feito pelo INSS.", "Se algum período ou salário de contribuição ficou de fora.", "Se o direito à revisão ainda está no prazo, que em regra é de 10 anos a partir do primeiro pagamento."],
  docs=["Carta de concessão do benefício.", "Extrato CNIS.", "Carteira de trabalho e documentos de períodos não considerados.", "Cópia do processo administrativo, que pode ser pedida ao INSS."],
  negado="Quando o INSS não corrige o valor, é possível recorrer ou propor ação judicial. As parcelas atrasadas costumam ser limitadas aos últimos 5 anos antes do pedido.",
  artigo="beneficio-negado-pelo-inss-o-que-fazer", artigo_t="Benefício negado pelo INSS: o que fazer",
  faq=[("Qual é o prazo para pedir a revisão?", "Em regra, 10 anos contados do primeiro pagamento do benefício. Por isso conferir cedo é importante."),
       ("Como saber se o meu benefício está com valor errado?", "Comparando o cálculo do INSS com o seu histórico de contribuições e de trabalho. É uma análise técnica, feita sobre os documentos."),
       ("Atrasados são pagos de uma vez?", "Dependem do valor e do tipo de ação. Podem ser pagos por RPV ou precatório, com prazos diferentes.")]),
]

def beneficio_page(b):
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in b["faq"])
    extra = ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in b["faq"]]}) + "\n" + \
        ld({"@context": "https://schema.org", "@type": "Service", "name": b["titulo"], "serviceType": "Advocacia previdenciária",
            "provider": {"@type": "LegalService", "name": NOME, "url": DOMAIN + "/"}, "areaServed": {"@type": "Country", "name": "Brasil"}})
    return head(f"{b['titulo']}: como funciona e quando buscar ajuda | {NOME}", b["desc"], b["slug"] + ".html", extra) + f'''
{NAV}
<main class="art">
  <div class="wrap narrow">
    <p class="crumb"><a href="index.html#atuacao">Benefícios</a> · {b["titulo"]}</p>
    <h1>{b["h1"]}</h1>
    <div class="prose">
      <p class="lead2">{b["intro"]}</p>
      <h2>Quem costuma poder pedir</h2>{li(b["quem"])}
      <h2>O que é analisado no seu caso</h2>{li(b["analise"])}
      <h2>Documentos úteis</h2>{li(b["docs"])}
      <h2>Se o INSS negou</h2><p>{b["negado"]}</p>
      <p>Leia também: <a href="{b["artigo"]}.html">{b["artigo_t"]}</a>.</p>
    </div>
    <h2 class="h2s">Dúvidas frequentes</h2>
    <div class="faq">{faq_html}</div>
    {cta()}
    <p class="note">Conteúdo informativo, sem caráter de consulta jurídica e sem promessa de resultado. As regras previdenciárias mudam com frequência. Última revisão: {TODAY}.</p>
  </div>
</main>
{FOOTER}
</body>
</html>
'''

# ------------------------------------------------------------------ como funciona
def como_funciona_page():
    return head(f"Como funciona o atendimento | {NOME}",
        "Veja como é o atendimento: primeiro contato pelo WhatsApp sem enviar documentos, análise do caso, contrato e acompanhamento do processo, tudo online.",
        "como-funciona.html") + f'''
{NAV}
<main class="art">
  <div class="wrap narrow">
    <h1>Como funciona o atendimento</h1>
    <p class="sub">Tudo é feito à distância, pelo WhatsApp, para clientes de qualquer cidade do Brasil.</p>
    <ol class="steps stepsv">
      <li><b>1. Primeiro contato</b><span>Você conta o que aconteceu. Neste primeiro contato não é preciso enviar documentos: serve para entender a sua procura e explicar como funciona o atendimento.</span></li>
      <li><b>2. Análise do caso</b><span>Conferimos o CNIS, a carta do INSS e os laudos para ver quais são os caminhos possíveis e o que ainda falta.</span></li>
      <li><b>3. Explicação e contrato</b><span>Se houver caminho, explicamos com clareza as possibilidades, os prazos esperados e como funcionam os honorários. Tudo fica registrado em contrato antes de qualquer pagamento.</span></li>
      <li><b>4. Pedido ou ação</b><span>Fazemos o requerimento no INSS ou damos entrada no processo nos Juizados Especiais Federais, que são eletrônicos.</span></li>
      <li><b>5. Acompanhamento</b><span>Você é avisado das perícias, audiências e decisões e orientado sobre como se preparar para cada etapa.</span></li>
    </ol>
    <div class="prose">
      <h2>Para a análise, separe</h2>
      <ul>
        <li>Documento de identidade e CPF</li>
        <li>Comprovante de residência</li>
        <li>Carta de indeferimento ou extrato do INSS</li>
        <li>Laudos, exames e receitas, nos casos de saúde</li>
        <li>CadÚnico, nos casos de BPC/LOAS</li>
        <li>Carteira de trabalho, se tiver</li>
      </ul>
      <h2>Como confirmar que você está falando com o escritório</h2>
      <p>Golpes envolvendo o nome de advogados e do INSS são frequentes. Antes de enviar documentos ou fazer qualquer pagamento, confira estes pontos:</p>
      <ul>
        <li>O endereço deste site: <strong>luanaluz.adv.br</strong>.</li>
        <li>O WhatsApp do escritório: <strong>(21) 99114-8753</strong>.</li>
        <li>A inscrição da advogada na OAB/RJ, número <strong>204.245</strong>, que pode ser conferida no Cadastro Nacional dos Advogados, no site da OAB.</li>
      </ul>
      <p>Em caso de dúvida sobre uma mensagem, confirme com o escritório por este número antes de seguir.</p>
    </div>
    {cta("Pronto para a conversa inicial?", "Conte o que aconteceu. A conversa inicial serve para entender o caso e indicar o melhor caminho.")}
  </div>
</main>
{FOOTER}
</body>
</html>
'''

# ------------------------------------------------------------------ sobre
def sobre_page():
    extra = ld({"@context": "https://schema.org", "@type": "Person", "name": "Luana Rebeca Silva da Luz",
                "jobTitle": "Advogada previdenciarista", "identifier": "OAB/RJ 204.245", "url": DOMAIN + "/sobre.html",
                "worksFor": {"@type": "LegalService", "name": NOME, "url": DOMAIN + "/"},
                "knowsAbout": ["Direito previdenciário", "BPC/LOAS", "Benefícios por incapacidade", "Juizados Especiais Federais"]})
    return head(f"Dra. Luana Luz, advogada previdenciarista | {NOME}",
        "Conheça a Dra. Luana Luz, advogada previdenciarista OAB/RJ 204.245, com atuação nos Juizados Especiais Federais e atendimento online em todo o Brasil.",
        "sobre.html", extra) + f'''
{NAV}
<main class="art">
  <div class="wrap narrow">
    <h1>Dra. Luana Luz</h1>
    <p class="sub">Advogada previdenciarista · OAB/RJ 204.245</p>
    <div class="prose">
      <p>Atuo no direito previdenciário, à frente do meu próprio escritório, com benefícios do INSS nos Juizados Especiais Federais. Atendo clientes de todo o Brasil, de forma online.</p>
      <p>O meu trabalho é fazer com que a pessoa entenda a situação do seu benefício: o que aconteceu, quais são as possibilidades e quais são os próximos passos, antes de decidir qualquer coisa. Sem juridiquês e com acompanhamento durante todo o processo.</p>
      <h2>Áreas de atuação</h2>
      <ul>
        <li><a href="auxilio-por-incapacidade.html">Auxílio por incapacidade</a></li>
        <li><a href="bpc-loas.html">BPC/LOAS</a></li>
        <li><a href="aposentadorias.html">Aposentadorias</a></li>
        <li><a href="auxilio-acidente.html">Auxílio-acidente</a></li>
        <li><a href="pensao-por-morte.html">Pensão por morte</a></li>
        <li><a href="revisao-de-beneficio.html">Revisões e atrasados</a></li>
      </ul>
      <h2>Informações profissionais</h2>
      <ul>
        <li>Luana Luz Sociedade Individual de Advocacia</li>
        <li>OAB/RJ 204.245</li>
        <li>Atendimento online para todo o Brasil</li>
        <li>WhatsApp: (21) 99114-8753</li>
      </ul>
    </div>
    {cta()}
  </div>
</main>
{FOOTER}
</body>
</html>
'''

# ------------------------------------------------------------------ orientação inicial (questionário)
ORIENT = {
 "bpc": ("BPC/LOAS", ["Confira se o CadÚnico da família está atualizado.", "Separe documentos e comprovantes de renda de todos que moram na casa.", "Se for caso de deficiência, reúna laudos e exames recentes."], "bpc-loas.html"),
 "incapacidade": ("Auxílio por incapacidade (auxílio-doença)", ["Guarde laudos, exames e receitas, com data e assinatura.", "Peça o extrato CNIS para conferir as contribuições.", "Se houve perícia, guarde a carta do INSS com o resultado."], "auxilio-por-incapacidade.html"),
 "acidente": ("Auxílio-acidente", ["Reúna laudos que descrevam a sequela.", "Guarde a CAT, se foi acidente de trabalho.", "Separe cartas de benefícios por incapacidade que você já recebeu."], "auxilio-acidente.html"),
 "aposentadoria": ("Aposentadoria", ["Peça o extrato CNIS e confira vínculos e contribuições.", "Reúna carteira de trabalho e carnês.", "Se trabalhou em ambiente nocivo ou no campo, procure documentos desse período."], "aposentadorias.html"),
 "pensao": ("Pensão por morte", ["Separe a certidão de óbito e os documentos de quem pede.", "Reúna provas do casamento ou da união estável, se for o caso.", "Observe os prazos: pedir cedo faz diferença."], "pensao-por-morte.html"),
 "revisao": ("Revisão de benefício", ["Separe a carta de concessão do benefício.", "Peça o extrato CNIS.", "Reúna documentos de períodos que podem ter ficado de fora."], "revisao-de-beneficio.html"),
 "outro": ("Outro assunto previdenciário", ["Separe os documentos pessoais e a carta ou extrato do INSS.", "Anote datas e o que o INSS informou.", "Conte o caso com calma na conversa inicial."], "como-funciona.html"),
}

def orientacao_page():
    data = json.dumps({k: {"nome": v[0], "passos": v[1], "pagina": v[2]} for k, v in ORIENT.items()}, ensure_ascii=False)
    opcoes = "".join(f'<button type="button" class="opt" data-b="{k}">{v[0]}</button>' for k, v in ORIENT.items())
    js = '''<script>
(function(){
var D=%s, WA="%s", st={b:"",s:""};
var $=function(i){return document.getElementById(i)};
function show(n){["q1","q2","q3","res"].forEach(function(i){$(i).hidden=(i!==n)});$("bar").style.width=({q1:"25%%",q2:"55%%",q3:"80%%",res:"100%%"})[n];}
document.querySelectorAll("#q1 .opt").forEach(function(b){b.addEventListener("click",function(){st.b=b.getAttribute("data-b");show("q2");});});
document.querySelectorAll("#q2 .opt").forEach(function(b){b.addEventListener("click",function(){st.s=b.textContent;show("q3");});});
$("back2").addEventListener("click",function(){show("q1")});
$("back3").addEventListener("click",function(){show("q2")});
$("go").addEventListener("click",function(){
  var d=D[st.b], nome=$("nome").value.trim();
  $("rt").textContent=d.nome;
  $("rl").innerHTML=d.passos.map(function(p){return "<li>"+p+"</li>"}).join("");
  $("rp").href=d.pagina;
  var msg="Olá, Dra. Luana! Vim pelo site e gostaria de orientação sobre: "+d.nome+". Situação: "+st.s+"."+(nome?" Meu nome é "+nome+".":"");
  $("rw").href=WA+"?text="+encodeURIComponent(msg);
  show("res");
});
$("restart").addEventListener("click",function(){st={b:"",s:""};show("q1")});
})();
</script>''' % (data, WA)
    return head(f"Orientação inicial: descubra o caminho para o seu caso | {NOME}",
        "Responda 3 perguntas rápidas, veja o que separar e continue a conversa pelo WhatsApp. Nada é guardado ou enviado até você clicar em continuar.",
        "orientacao.html") + f'''
{NAV}
<main class="art">
  <div class="wrap narrow">
    <h1>Orientação inicial</h1>
    <p class="sub">Três perguntas rápidas para você saber o que separar e seguir para a conversa. As respostas ficam só no seu aparelho: nada é enviado até você clicar no WhatsApp.</p>
    <div class="quiz">
      <div class="progress" aria-hidden="true"><div id="bar" style="width:25%"></div></div>
      <div id="q1"><h2>Qual é o assunto?</h2><div class="opts">{opcoes}</div></div>
      <div id="q2" hidden><h2>Em que ponto você está?</h2><div class="opts">
        <button type="button" class="opt">O INSS negou o pedido</button>
        <button type="button" class="opt">O benefício foi cortado ou cessado</button>
        <button type="button" class="opt">O pedido está em análise</button>
        <button type="button" class="opt">Ainda não fiz o pedido</button>
        <button type="button" class="opt">Já recebo, mas acho que o valor está errado</button>
      </div><button type="button" class="linkbtn" id="back2">Voltar</button></div>
      <div id="q3" hidden><h2>Como podemos te chamar?</h2><p class="sub">Opcional.</p>
        <label class="lbl" for="nome">Seu primeiro nome</label>
        <input id="nome" type="text" autocomplete="given-name" maxlength="40">
        <div class="row"><button type="button" class="btn" id="go">Ver orientação</button><button type="button" class="linkbtn" id="back3">Voltar</button></div>
      </div>
      <div id="res" hidden>
        <h2>Assunto: <span id="rt"></span></h2>
        <p>Para a conversa inicial, vale já separar:</p>
        <ul id="rl"></ul>
        <p class="note">Esta orientação é geral e não substitui a análise do seu caso.</p>
        <div class="row"><a class="btn" id="rw" href="{WA}">Continuar no WhatsApp</a><a class="btn ghost2" id="rp" href="#">Ler sobre este benefício</a></div>
        <button type="button" class="linkbtn" id="restart">Recomeçar</button>
      </div>
    </div>
  </div>
</main>
{FOOTER}
{js}
</body>
</html>
'''

# ------------------------------------------------------------------ home
def build_index():
    s = open('index_base.html', encoding='utf-8').read()
    # navegação
    s = re.sub(r'<nav aria-label="Principal">.*?</nav>', NAV_INNER, s, flags=re.S)
    s = s.replace('<a class="brand" href="#inicio"', '<a class="brand" href="index.html"')
    s = s.replace('alt="Luana Luz Advocacia Especializada"', 'alt="Luana Luz Advocacia"')
    s = s.replace('Logo Luana Luz Advocacia Especializada', 'Logo Luana Luz Advocacia')
    # hero: botão secundário leva à orientação
    s = s.replace('<a class="btn ghost" href="#atuacao">Ver áreas de atuação</a>', '<a class="btn ghost" href="orientacao.html">Fazer a orientação inicial</a>')
    # cards de atuação viram links
    mapa = {"Auxílio por incapacidade": "auxilio-por-incapacidade", "BPC/LOAS": "bpc-loas", "Aposentadorias": "aposentadorias",
            "Auxílio-acidente": "auxilio-acidente", "Pensão por morte": "pensao-por-morte", "Revisões e atrasados": "revisao-de-beneficio"}
    for t, slug in mapa.items():
        pat = re.compile(r'<article class="card"><h3>' + re.escape(t) + r'</h3><p>(.*?)</p></article>')
        s = pat.sub(lambda m: f'<article class="card"><h3><a href="{slug}.html">{t}</a></h3><p>{m.group(1)}</p><a class="more" href="{slug}.html">Saiba mais</a></article>', s, count=1)
    # como funciona: link para a página completa
    s = s.replace('<div class="docs">', '<p style="margin-top:22px"><a class="more" href="como-funciona.html">Ver o atendimento em detalhes</a></p>\n    <div class="docs">', 1)
    # sobre: link
    s = s.replace('<div class="facts">', '<p><a class="more" href="sobre.html">Conheça mais</a></p>\n      <div class="facts">', 1)
    # seção de conteúdo
    sec = f'''<section class="sec" id="artigos">
  <div class="wrap">
    <h2>Conteúdo</h2>
    <p class="sub">Explicações em linguagem simples sobre benefícios do INSS.</p>
    <div class="grid">{cards(POSTS[:3])}</div>
    <p style="margin-top:24px"><a class="more" href="artigos.html">Ver todo o conteúdo</a></p>
  </div>
</section>

'''
    marker = '<section class="sec alt" id="duvidas">'
    assert marker in s
    s = s.replace(marker, sec + marker)
    # SEO
    lds = {"@context": "https://schema.org", "@type": "LegalService", "name": NOME, "url": DOMAIN + "/", "logo": DOMAIN + "/logo.png",
           "telephone": "+55 21 99114-8753", "areaServed": {"@type": "Country", "name": "Brasil"},
           "knowsAbout": ["Direito previdenciário", "BPC/LOAS", "Auxílio-acidente", "Aposentadorias", "Benefícios por incapacidade"],
           "sameAs": ["https://instagram.com/luanaluz.adv"]}
    s = s.replace('</head>', f'<link rel="canonical" href="{DOMAIN}/">\n<meta property="og:title" content="{NOME}">\n<meta property="og:description" content="Advocacia previdenciária com atuação em todo o Brasil.">\n<meta property="og:type" content="website">\n<meta property="og:locale" content="pt_BR">\n{ld(lds)}\n</head>', 1)
    open('index.html', 'w', encoding='utf-8').write(s)

NAV_INNER = NAV[NAV.index('<nav'):NAV.index('</nav>') + 6]

# ------------------------------------------------------------------ css
css = open('style_base.css', encoding='utf-8').read()
css += '''
/* v2 */
.more{color:var(--accent-text);font-weight:600;text-decoration:none;border-bottom:2px solid var(--accent)}
.more:hover{filter:brightness(1.1)}
.card .tag{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--accent-text);font-weight:600;margin:0 0 6px}
.card h3 a{text-decoration:none;color:inherit}
.card h3 a:hover{text-decoration:underline}
.card .more{display:inline-block;margin-top:14px}
.art{padding:56px 0 72px}
.art h1{font-size:clamp(28px,4.4vw,40px);font-weight:900}
.art .sub{margin-top:12px;color:var(--muted)}
.narrow{max-width:760px}
.crumb{font-size:15px;color:var(--muted);margin-bottom:12px}
.crumb a{color:var(--accent-text);text-decoration:none;font-weight:600}
.meta{color:var(--muted);font-size:15px;margin:14px 0 28px}
.prose h2{font-size:23px;margin:34px 0 10px}
.prose p{margin:0 0 14px;max-width:68ch}
.prose ul{margin:0 0 14px;padding-left:22px;max-width:68ch}
.prose li{margin-bottom:8px}
.prose a{color:var(--accent-text);font-weight:600}
.lead2{font-size:19px;margin-top:18px !important}
.h2s{font-size:23px;margin:34px 0 10px}
.cta-box{margin-top:44px;background:var(--navy);color:var(--on-navy);border-radius:10px;padding:28px;border-left:5px solid var(--accent)}
.cta-box h2{font-size:22px;color:var(--on-navy)}
.cta-box p{margin-top:8px;opacity:.9}
.cta-box .btn{margin-top:18px;margin-right:10px}
.cta-box .btn.ghost{color:var(--on-navy)}
.art .grid{margin-bottom:8px}
.note{margin-top:20px;color:var(--muted);font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 26px}
.chip{border:1px solid var(--accent-text);background:transparent;color:inherit;font:inherit;font-size:15px;padding:7px 14px;border-radius:999px;cursor:pointer}
.chip.on{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.fnav{font-size:15px}
.fnav a{color:inherit}
.stepsv{grid-template-columns:1fr !important;margin-top:26px}
.quiz{margin-top:28px;border:1px solid var(--line, rgba(128,128,128,.35));border-radius:12px;padding:28px}
.quiz h2{font-size:22px;margin-bottom:14px}
.progress{height:6px;border-radius:6px;background:rgba(128,128,128,.25);margin-bottom:22px;overflow:hidden}
.progress div{height:100%;background:var(--accent);transition:width .3s}
.opts{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
@media (max-width:600px){.opts{grid-template-columns:1fr}.quiz{padding:20px}}
.opt{font:inherit;text-align:left;padding:14px 16px;border-radius:8px;border:1px solid rgba(128,128,128,.45);background:transparent;color:inherit;cursor:pointer}
.opt:hover,.opt:focus-visible{border-color:var(--accent);outline:2px solid var(--accent);outline-offset:1px}
.linkbtn{background:none;border:0;font:inherit;color:var(--accent-text);text-decoration:underline;cursor:pointer;padding:12px 4px;margin-top:6px}
.lbl{display:block;margin:16px 0 6px;font-weight:600}
.quiz input[type=text]{font:inherit;padding:12px 14px;border-radius:8px;border:1px solid rgba(128,128,128,.55);background:transparent;color:inherit;width:100%;max-width:360px}
.row{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-top:20px}
.ghost2{background:transparent;border:2px solid var(--accent-text);color:var(--accent-text)}
#res ul{padding-left:22px;margin:10px 0}
#res li{margin-bottom:8px}
'''
open('style.css', 'w', encoding='utf-8').write(css)

# ------------------------------------------------------------------ gerar tudo
build_index()
for p in POSTS:
    open(p["slug"] + ".html", 'w', encoding='utf-8').write(post_page(p))
for b in BENEFICIOS:
    open(b["slug"] + ".html", 'w', encoding='utf-8').write(beneficio_page(b))
open('artigos.html', 'w', encoding='utf-8').write(list_page())
open('como-funciona.html', 'w', encoding='utf-8').write(como_funciona_page())
open('sobre.html', 'w', encoding='utf-8').write(sobre_page())
open('orientacao.html', 'w', encoding='utf-8').write(orientacao_page())

# ------------------------------------------------------------------ chamada "falar com atendente" (todas as páginas)
WAT = WA + "?text=" + "Ol%C3%A1%21%20Vim%20pelo%20site%20e%20gostaria%20de%20falar%20com%20um%20atendente."
BAR = f'''<div class="atend-bar"><div class="wrap"><span><b>Atendimento online para todo o Brasil.</b> Converse agora com um atendente e conte o seu caso.</span><a class="btn" href="{WAT}">Falar com um atendente</a></div></div>'''
FLOAT = f'<a class="atend-float" href="{WAT}" aria-label="Falar com um atendente pelo WhatsApp"><span class="dot"></span>Falar com um atendente</a>'
for f in [x for x in glob.glob('*.html') if x != 'index_base.html']:
    h = open(f, encoding='utf-8').read()
    h = h.replace('<a class="btn" href="%s">WhatsApp</a>' % WA, '<a class="btn" href="%s">Falar com atendente</a>' % WAT)
    h = h.replace('Falar pelo WhatsApp', 'Falar com um atendente agora').replace('Contato pelo WhatsApp', 'Falar com um atendente').replace('Chamar no WhatsApp', 'Falar com um atendente')
    h = h.replace('href="%s"' % WA, 'href="%s"' % WAT)
    if 'atend-bar' not in h:
        h = h.replace('</header>', '</header>\n' + BAR, 1)
        h = h.replace('</body>', FLOAT + '\n</body>', 1)
    open(f, 'w', encoding='utf-8').write(h)
css2 = '''
/* chamada atendente */
.atend-bar{background:var(--accent);color:var(--accent-ink)}
.atend-bar .wrap{display:flex;align-items:center;justify-content:center;gap:18px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px;font-size:17px;text-align:center}
.atend-bar .btn{background:var(--accent-ink);color:#fff;border-color:var(--accent-ink);padding:8px 18px;font-size:16px}
.atend-float{position:fixed;right:20px;bottom:20px;z-index:20;display:flex;align-items:center;gap:10px;background:#1f9d55;color:#fff;font-weight:700;font-size:18px;text-decoration:none;padding:15px 22px;border-radius:999px;box-shadow:0 6px 20px rgba(0,0,0,.28)}
.atend-float:hover{filter:brightness(1.08)}
.atend-float .dot{width:12px;height:12px;border-radius:50%;background:#fff;box-shadow:0 0 0 0 rgba(255,255,255,.8);animation:pulso 1.8s infinite}
@keyframes pulso{70%{box-shadow:0 0 0 12px rgba(255,255,255,0)}100%{box-shadow:0 0 0 0 rgba(255,255,255,0)}}
@media (max-width:600px){.atend-float{left:12px;right:12px;bottom:12px;justify-content:center}body{padding-bottom:76px}}
'''
open('style.css', 'a', encoding='utf-8').write(css2)

urls = ["", "orientacao.html", "como-funciona.html", "sobre.html", "artigos.html"] + [b["slug"] + ".html" for b in BENEFICIOS] + [p["slug"] + ".html" for p in POSTS]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(
    f'  <url><loc>{DOMAIN}/{u}</loc><lastmod>{TODAY_ISO}</lastmod></url>' for u in urls) + '\n</urlset>\n'
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
open('robots.txt', 'w').write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
print("ok", len(urls), "páginas")
