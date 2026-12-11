# Como publicar um artigo novo

1. Crie um arquivo na pasta `conteudo/`, por exemplo `conteudo/meu-artigo.md`. O nome do arquivo vira o endereço da página.
2. Comece com este cabeçalho:

```
---
titulo: Título do artigo
tag: BPC/LOAS
descricao: Resumo de até 160 caracteres que aparece no Google.
data: 2026-12-15
---
Texto do artigo aqui.

## Subtítulo

- lista com marcadores
- outro item
```

3. Rode `python3 build.py`. Ele gera as páginas, a lista de conteúdo, o sitemap e a página inicial.
4. Envie a pasta do site de novo ao Cloudflare Pages.

Tags usadas hoje: BPC/LOAS, Auxílio por incapacidade, Auxílio-acidente, Aposentadorias, Negativa do INSS.
Regras da OAB: só conteúdo informativo, sem promessa de resultado, sem depoimento de cliente e sem chamada para contratar.
