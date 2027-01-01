# Douglas Ferreira website

Site pessoal em Hugo publicado pelo GitHub Pages em `https://degeferreira.me/`.

## Migração de domínio

O domínio canônico é `degeferreira.me` e o repositório é `degeferreira/website`.
Configure o mesmo domínio em Settings > Pages no GitHub e mantenha o DNS do
novo domínio apontado para GitHub Pages. Os redirecionamentos do domínio antigo
devem preservar caminhos e parâmetros, incluindo uma regra separada para o
Orkut Archive em `orkutarchive.degeferreira.me`.

Cadastre e verifique o novo domínio no Webmention.io, Bridgy Fed e Google Search
Console. A migração não renomeia contas nas redes sociais nem altera tokens.
O estado social preserva os caminhos dos arquivos e os IDs publicados; somente
os permalinks internos são atualizados para evitar republicações duplicadas.

## Desenvolvimento local

Requisitos:

- Hugo Extended `0.152.2` ou compatível.
- Python 3 para as validações locais.

Comandos úteis:

```bash
hugo server
hugo --minify --printPathWarnings --destination /tmp/website-build --cleanDestinationDir
python3 scripts/validate_site.py --site-dir /tmp/website-build
```

O diretório `public/` existe no repositório, mas para testes locais prefira gerar o build em `/tmp/...` para evitar mudanças acidentais em arquivos publicados.

## Criação de posts

Crie posts dentro de `content/en/blog/` ou `content/pt/blog/`. O arquétipo padrão inclui:

```yaml
---
title: ""
date:
draft: true
description: ""
tags: []
categories: []
lang: "pt-BR"
federate: false
social_text: ""
image: ""
---
```

Campos principais:

- `draft`: mantenha `true` enquanto o texto não deve ser publicado.
- `description`: resumo usado por metadados, Microformats2 e RSS.
- `tags`: use `newsletter` para incluir o post no RSS mensal.
- `categories`: categorias públicas do site.
- `lang`: idioma do artigo, por exemplo `pt-BR` ou `en`.
- `post_kind`: use `blogpost` para artigo com link social; use `micropost` para nota curta de até 300 caracteres.
- `federate`: use `true` somente em posts públicos que devem ser enviados via Bridgy Fed.
- `syndicate_bluesky`, `syndicate_mastodon`, `syndicate_linkedin`: republicam o post pelas APIs diretas quando os segredos estiverem configurados.
- `social_intro`: texto opcional antes do resumo/link em blogposts.
- `social_text`: texto curto opcional para divulgação/federação.
- `image`: imagem destacada opcional quando não houver recurso de página.
- `show_image_in_photos`: quando `true`, a imagem do post também aparece na grade de fotografias.
- `photo_caption`: legenda usada na grade de fotografias quando o post envia imagem para lá.

## Sveltia CMS

O painel de edição fica em:

```text
https://degeferreira.me/admin/
```

O site usa Sveltia CMS via CDN, sem dependências npm. A configuração está em `static/admin/config.yml` e usa o backend GitHub:

- repositório: `degeferreira/website`;
- branch: `main`;
- mídia enviada pelo CMS: `static/uploads`;
- URL pública da mídia: `/uploads`.

Para entrar:

1. Abra `https://degeferreira.me/admin/`.
2. Clique em “Sign In with Token”.
3. Gere um Personal Access Token no GitHub com permissão de escrita para este repositório.
4. Cole o token no navegador.

O token fica salvo no armazenamento local do navegador. Não coloque tokens, senhas ou chaves em arquivos do repositório.

No CMS é possível editar:

- em **Site settings**, o subtítulo do cabeçalho, a apresentação da homepage,
  a minibiografia do Kit de mídia, o título do feed e o aviso de tradução;
- em **Links e perfis**, os endereços públicos de redes sociais, perfis acadêmicos,
  e-mail, Newsletter e Podcast, compartilhados pelos dois idiomas;
- em **Kit de mídia**, os arquivos originais, dimensões e créditos das fotos;
- em **Datas originais da imprensa**, as datas exibidas em Na mídia;
- posts em inglês em `content/en/blog`;
- posts em português em `content/pt/blog`;
- microposts em inglês e português;
- livros em `content/en/books`;
- fotografias em `content/en/photos`;
- páginas Sobre e Pesquisa em inglês e português, incluindo o retrato e as áreas de pesquisa;
- ferramentas em inglês e português, com URL direta, imagem quadrada e descrição;
- página pública da newsletter.

Ao criar posts pelo CMS:

- mantenha `draft` ligado até o texto estar pronto;
- use a tag `newsletter` para incluir o post no RSS mensal;
- deixe `federate` ligado para federar o post público via Bridgy Fed;
- use `post_kind = "micropost"` apenas quando o texto limpo tiver até 300 caracteres;
- ligue `syndicate_bluesky`, `syndicate_mastodon` ou `syndicate_linkedin` para republicar via API direta;
- use `social_intro` e `social_text` para controlar o texto que acompanha links de blogposts;
- desligue `federate` quando o post não deve ser enviado ao Bridgy Fed.

Uma etapa futura opcional é trocar o login por token por OAuth usando o Sveltia CMS Authenticator ou outro cliente OAuth compatível. Isso exige configurar app/cliente externo e credenciais fora deste repositório.

## IndieWeb, Webmentions e Bridgy Fed

O site inclui marcação Microformats2 com `h-card`, `h-feed` e `h-entry`. O `<head>` publica endpoints do Webmention.io:

- `https://webmention.io/degeferreira.me/webmention`
- `https://webmention.io/degeferreira.me/xmlrpc`

O editor permite marcar o link da interação com `notify_target` e outros destinos com `webmention_targets`. O fluxo `webmentions.yml` verifica o HTML publicado, descobre o endpoint e registra os envios em `data/social/webmentions.json`. O histórico inicial evita republicar conteúdo antigo. Para o Bridgy Fed, a opção `federate` inclui o link de destino e habilita os avisos de publicação, alteração e remoção. O cadastro no Webmention.io e a conexão do domínio no Bridgy Fed são necessários para a entrega.

Em **Notas** e **Escritos**, selecione a interação, o link e os destinos. Para eventos, preencha início e fim. Para respostas a convites, escolha a presença. Informe o nome do lugar para visitas e fotos. A localização exata só aparece quando `publish_location` está ativo. O fluxo de publicação remove coordenadas embutidas nos arquivos de imagem. Como o repositório do site é público, evite enviar arquivos originais com dados privados.

As páginas **Agora**, **O que uso e sobre o site** e **Blogs recomendados** ficam em **Sobre** no editor. A página Agora mostra os livros de status `reading` e permite editar as atividades separadamente. A tradução automática inclui as três páginas. A tradução de uma interação não aciona novo envio às redes ou às páginas citadas.

### Moderação

A coleta diária consulta as redes e o Webmention.io. As pendências ficam em `degeferreira/website-moderation`, um repositório privado acessado pela chave `MODERATION_DEPLOY_KEY` do GitHub Actions. No editor, abra **Moderação** e informe um token do GitHub com permissão de leitura e escrita de conteúdo apenas nesse repositório. O painel mantém o token somente na memória da página. A próxima coleta publica as decisões em `data/social/approved.json`. Para antecipar a atualização, execute **Collect social replies**. Curtidas e republicações aparecem sem texto. Uma alteração no texto de uma resposta exige nova revisão.

## Publicação social direta

Além do Bridgy Fed, o repositório tem automação direta por GitHub Actions em `.github/workflows/social.yml`.

Segredos necessários:

- `BLUESKY_HANDLE`
- `BLUESKY_APP_PASSWORD`
- `BLUESKY_PDS`, opcional; usa `https://bsky.social` quando não existir.
- `MASTODON_INSTANCE`
- `MASTODON_ACCESS_TOKEN`
- `LINKEDIN_ACCESS_TOKEN`
- `LINKEDIN_AUTHOR_URN`
- `LINKEDIN_VERSION`, opcional; usa `202606` quando não existir.

O script `scripts/social_publish.py` publica apenas posts públicos com algum `syndicate_* = true`. Ele grava os links em `data/social/syndication.json` para evitar republicações duplicadas e para que o site mostre links `u-syndication`.

Microposts são enviados como texto direto. Blogposts são enviados como texto + URL canônica. Se um micropost público passar de 300 caracteres, a validação falha.

O workflow **Collect social replies** coleta as respostas diariamente às 03h17 de São Paulo e atualiza o site quando há mudanças nas aprovações. Pode também ser executado manualmente pelo GitHub Actions.

Para testar sem postar:

```bash
python3 scripts/social_publish.py --dry-run
python3 scripts/social_collect_comments.py --dry-run --queue /tmp/website-moderation/queue.json
```

## Tradução automática

As conversas incluem um link para responder no Threads. A coleta de respostas públicas usa a permissão `threads_read_replies`; ela precisa estar concedida no token, além de habilitada no app. Falhas da API preservam as respostas do Threads já coletadas. As respostas aprovadas aparecem no próximo build do site.

Imagens no feed têm limites de 240px de largura e 200px de altura, preservando a proporção. Arquivos locais JPEG/PNG/WebP são convertidos em miniaturas WebP de até 480x400 para telas de alta densidade. Imagens externas continuam com carregamento sob demanda, sem download externo durante o build.

### Configurar publicação no Threads

O CMS oferece o switch `syndicate_threads` em escritos e notas EN/PT, ativado por padrão. Desativar o switch impede o envio ao Threads. Traduções herdam essa escolha. Nos itens antigos sem esse campo, o Threads segue a seleção de Bluesky ou Mastodon. O Mastodon continua ativo mesmo sem o ícone no perfil.

1. Crie um app em https://developers.facebook.com/apps/ com o caso de uso Threads API. Adicione sua conta como testadora e aceite o convite no Threads enquanto o app estiver em desenvolvimento.
2. Configure uma URL de redirecionamento OAuth. Autorize a conta com `threads_basic` e `threads_content_publish`.
3. Troque o código no endpoint `https://graph.threads.net/oauth/access_token`, com Threads App ID, App Secret, `grant_type=authorization_code` e a mesma `redirect_uri` da autorização. A resposta fornece token e `user_id`.
4. Troque o token curto por um de longa duração em `/access_token`, com `grant_type=th_exchange_token`, App Secret e token curto, seguindo a documentação oficial abaixo.
5. Em GitHub > Settings > Secrets and variables > Actions, adicione `THREADS_USER_ID` e `THREADS_ACCESS_TOKEN`. Nunca coloque tokens ou App Secret no repositório.

O token longo dura aproximadamente 60 dias. O workflow `Refresh Threads token` renova semanalmente, às segundas às 09:17 UTC (06:17 em Brasília), e atualiza `THREADS_ACCESS_TOKEN`. Ele também pode ser executado manualmente em Actions. Cadastre `THREADS_SECRET_UPDATE_TOKEN` com um fine-grained PAT limitado ao repositório e permissão Secrets de leitura/escrita. Renove esse PAT antes de sua própria expiração. Falhas ficam visíveis no GitHub Actions; habilite notificações de workflows com falha na sua conta. Tokens da Meta expirados ou revogados exigem nova autorização. O token precisa ter ao menos 24 horas para ser renovado.

Para recuperar publicações pendentes, execute Actions > Social syndication > Run workflow. O estado guarda contêiner, ID e permalink. Se o resultado for ambíguo, o script verifica os posts recentes e interrompe a tentativa quando não consegue confirmar; confira a conta antes de limpar o estado pendente. Não apague registros de posts já publicados.

Notas são texto direto; escritos usam apresentação e URL, com limite de 500 caracteres. Sequências respondem ao item anterior. O token deve autorizar `threads_basic`, `threads_content_publish` e `threads_manage_replies` para sequências. A publicação automática no Instagram está desativada; não é necessária a permissão `threads_share_to_instagram`. Os registros históricos de tentativas de Stories são preservados apenas como histórico.

Documentação oficial: https://www.postman.com/meta/threads/collection/dht3nzz/threads-api


O workflow `.github/workflows/translate.yml` traduz posts publicados em português para inglês usando a OpenAI Responses API.

Segredos necessários:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`, opcional; usa `gpt-5.6` quando não existir.

Quando um post PT publicado muda, o script `scripts/translate_pt_to_en.py` cria ou atualiza um arquivo em `content/en/blog` ou `content/en/microposts` com:

- `auto_translated = true`;
- `translation_of` apontando para a URL original;
- `draft = false`;
- `federate = false`;
- `syndicate_bluesky = false`;
- `syndicate_mastodon = false`;
- `syndicate_linkedin = false`.

Se já existir um arquivo em inglês que não tenha `auto_translated = true`, o script não sobrescreve. A tradução automática faz commit direto em `main` com marcadores para evitar loops de workflow.

## Livros, fotografias, microposts e updates

Novas áreas públicas:

- `https://degeferreira.me/microposts/`
- `https://degeferreira.me/updates/`
- `https://degeferreira.me/books/`
- `https://degeferreira.me/photos/`

Livros são cadastrados no CMS com título, autor, capa, status, datas, nota e texto livre. Fotografias são cadastradas com imagem, legenda, tags e opção de aparecer no feed geral.

Posts de blog também podem aparecer na grade de fotos quando `show_image_in_photos = true` e `image` estiver preenchido. O feed `/updates/` reúne blogposts, microposts, fotos e livros em ordem cronológica.
## Ferramentas / Tools

As páginas `https://degeferreira.me/tools/` e `https://degeferreira.me/pt-br/tools/` são catálogos separados do feed de Atualizações. No Sveltia CMS, crie uma ferramenta com nome, URL direta, imagem quadrada, descrição e status de rascunho. Após publicar, o cartão abre a ferramenta em nova aba.

O ícone RSS ao lado dos links sociais aponta para o feed do idioma atual:

- `https://degeferreira.me/index.xml`
- `https://degeferreira.me/pt-br/index.xml`


## Newsletter e MailerLite

A página pública da newsletter fica em:

```text
https://degeferreira.me/newsletter/
```

O RSS exclusivo para campanha mensal fica em:

```text
https://degeferreira.me/newsletter/index.xml
```

Somente posts publicados com a tag exata `newsletter` entram nesse feed. Rascunhos não entram.

Configuração sugerida no MailerLite:

1. Crie uma campanha do tipo RSS.
2. Use `https://degeferreira.me/newsletter/index.xml`.
3. Escolha frequência mensal.
4. Configure envio apenas quando houver novos itens.
5. Defina remetente, assunto e grupo de assinantes.
6. Monte um template com imagem, título, resumo, data e botão “Ler no site”.
7. Teste a campanha antes de ativar.

Não há API do MailerLite neste repositório e nenhuma credencial deve ser armazenada aqui. O formulário de inscrição deve ser colado futuramente em `layouts/_partials/newsletter/mailer-form.html`.

Para remover um post do resumo mensal, retire a tag `newsletter`.

## Publicação

O deploy roda pelo workflow `.github/workflows/gh-pages.yml` em pushes para `main`. O workflow:

1. instala Hugo Extended `0.152.2`;
2. executa o build com `hugo --minify --printPathWarnings`;
3. roda `python3 scripts/validate_site.py --site-dir public`;
4. roda `python3 scripts/social_publish.py --dry-run`;
5. publica `public/` na branch `gh-pages`.

Não faça commit ou push sem revisar o build e as mudanças locais.

## Limitações conhecidas

- Webmention.io, Bridgy Fed e MailerLite exigem configuração manual nas respectivas contas.
- Curtidas e republicações são carregadas no navegador. Os textos aprovados entram no HTML estático.
- `/newsletter/` é a superfície canônica única da newsletter nesta etapa, sem versão separada por idioma.
- LinkedIn pode exigir aprovação e permissões específicas do app para publicar em perfil pessoal.
## Moderação dos comentários

Os comentários enviados pelo GitHub Discussions são públicos lá. Os enviados pelo Formspree chegam à caixa de entrada do formulário. Para exibir qualquer comentário direto no site, copie a referência do texto (por exemplo, `blog/meu-texto`), o nome público e o comentário para **Comentários → Comentários aprovados** no CMS. Ao salvar, o GitHub Pages publica o comentário nas duas versões do texto.

Para ativar o envio sem conta, crie um formulário Formspree, configure o destinatário e coloque seu identificador público em **Comentários → Canais de envio**. Para mudar a categoria usada pelo GitHub, configure no mesmo painel o slug de uma categoria do tipo aberta a discussões.

## V3-A e restauração da v2

A versão de produção seleciona `illustrationVariant = "subtle-likeness-v8"`. A alternativa geométrica continua disponível com `--environment v3-b`; não há alternador público. Conteúdo, URLs, feeds, CMS, configuração das integrações e estado social foram preservados.

Pontos de restauração desta publicação:

- `site-before-v3-20261208`: fonte originalmente publicada, antes das mudanças visuais locais.
- `site-v2-20261208` e branch `codex/site-v2-backup-20261208`: v2 aprovada, incluindo ajustes antes disponíveis apenas localmente.
- `site-v3-a-20261208`: V3-A publicada em um commit separado sobre a v2.

Para voltar à v2 sem apagar o histórico, em um checkout limpo e autenticado:

```bash
git fetch origin --tags
git switch main
git pull --ff-only
git revert --no-edit site-v3-portrait-20261208
git revert --no-edit site-v3-a-20261208
git push origin main
```

O push executa o workflow normal de validação e publicação do GitHub Pages. Em caso de conflito com alterações posteriores, interromper e revisar o conflito; não usar force push nem apagar o estado de publicação social. Os tokens e segredos do GitHub Actions não precisam ser alterados.

Para revisar localmente com Hugo Extended 0.152.2:

```bash
hugo server --environment v3-a --port 1315
hugo server --environment v3-b --port 1316
```

Os prompts e os arquivos das duas ilustrações estão em `design/v3-image-prompts.json` e `assets/img/profile-v3-*`. As variantes escuras são apresentadas por CSS, preservando os arquivos originais e sua transparência.

A ilustração revisada está no commit marcado `site-v3-portrait-20261208`. Para restaurar somente a ilustração anterior, execute `git revert --no-edit site-v3-portrait-20261208` e publique normalmente. O arquivo editorial original permanece em `assets/img/profile-v3-editorial.*`.

## Links e páginas institucionais

- Em **Links e perfis → Redes sociais, perfis e outros links**, edite os
  endereços compartilhados em `data/profile_links.yml`. Newsletter e Podcast
  usam os mesmos destinos na faixa fechável e nos atalhos da homepage e do
  Sobre. O RSS é gerado pelo Hugo para cada idioma. Os endereços exibidos no
  site são independentes das credenciais de publicação automática.
- O Sobre reúne as matérias de `content/en/media/` e `content/pt/media/`.
  Em **Datas originais da imprensa**, informe o slug e a data `AAAA-MM-DD`
  para substituir a data exibida em Na mídia sem alterar a ordem de
  Atualizações. O CMS edita `data/media_publication_dates.toml`.
- **Kit de mídia** edita `data/media_kit.toml`, com endereço do arquivo original,
  dimensões e crédito. As minibiografias usam os campos `bio` bilíngues de
  **Site settings**.
- Pesquisa mantém as URLs `/papers/` e `/pt-br/papers/`. No CMS, o campo
  **Artigos científicos** edita o corpo Markdown e **Outras seções de pesquisa**
  preenche a tabela TOML opcional `[research_sections]` em cada idioma.
