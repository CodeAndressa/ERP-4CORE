# Plano do site 4core.site: de vitrine genérica a máquina de lead

Escrito em 11/12/2026, depois de revisar o site no ar (desktop e celular), o código
(`CodeAndressa/4Core_Site`, branch `main`) e os dados do Supabase do site.

---

## 1. O diagnóstico em uma frase

O site não converte porque quase ninguém chega nele, e de quem chega a gente não
sabe o que faz. Mexer só no visual não resolve: primeiro tráfego e medição, depois
cara e texto.

## 2. Os números (fonte: Supabase do site, tabelas `daily_metrics`, `events`, `leads`)

| Mês | Visualizações | Visitantes | Cliques no WhatsApp | Formulários enviados |
|---|---|---|---|---|
| abr/2026 | 627 | 591 | 0 | 0 |
| mai/2026 | 322 | 296 | 0 | 0 |
| jun/2026 | 153 | 116 | 0 | 0 |
| jul/2026 | 83 | 81 | 0 | 0 |
| ago/2026 | 90 | 72 | 0 | 0 |
| set/2026 | 96 | 81 | 0 | 0 |
| out/2026 | 102 | 92 | 0 | 0 |
| nov/2026 | 145 | 122 | 0 | 0 |
| dez/2026 (até dia 11) | 95 | 90 | 0 | 0 |

- **Uns 3 visitantes por dia** desde julho (média de jul a nov: 90 visitantes/mês).
- **A tabela `leads` tem 1 registro no ano inteiro**, de 08/12/2026, vindo do chat.
- **Março é falso.** Os 4.775 acessos e 116 "formulários" de março vieram da rota
  `/api/analytics/populate`, que gera dado de teste: 4.757 dos 5.057 eventos de março
  têm a sessão "session-..." que só essa rota cria (cópia em
  `backup-eventos-falsos-marco-2026.json`), e as páginas `/sobre`, `/solucoes`, `/contato` e `/compliance` têm
  quase o mesmo número (918 a 959). É esse dado que faz o painel `/admin` mostrar
  "conversão de 5% a 6%". Na vida real, conversão medida é zero.
- **De onde vem quem chega (abr a dez):** Google 282 eventos, Instagram 49, YouTube 40,
  Facebook 34, anúncio do Google 22. O resto não tem origem registrada.
- **Para onde vai:** 80% das visualizações são na home (1.405 de 1.753). As páginas de
  produto quase não são vistas (catraca Box: 3; leitor facial: 3).

## 3. O que está quebrado (conserta antes de qualquer redesign)

| # | Problema | Evidência | Efeito |
|---|---|---|---|
| Q1 | **robots.txt e sitemap apontam para `4core.com.br`**, domínio que não responde | `curl https://www.4core.site/robots.txt` e `/sitemap.xml`; `src/lib/constants.ts:25` usa `4core.com.br` quando falta `NEXT_PUBLIC_SITE_URL` | O Google recebe um mapa de site que não existe. Uma busca por "4core.site controle de ponto Curitiba" não achou o site |
| Q2 | Sem `canonical`, sem `og:image`, sem dados estruturados (`LocalBusiness`) | HTML da home | Link compartilhado no WhatsApp e LinkedIn sai sem imagem; Google não sabe que é empresa de Curitiba |
| Q3 | **Clique no WhatsApp não é registrado** no botão flutuante (o principal) | `FloatingContactMenu.tsx` não chama `trackWhatsAppClick`; só o botão do fim da página e o `WhatsAppFloat` (que não está em uso) chamam | Zero clique de WhatsApp desde abril. Se lead veio pelo WhatsApp, o site não sabe |
| Q4 | **A primeira dobra demora a aparecer** | Medição única no navegador do app, celular emulado: primeira pintura em 8,6 s, resposta do servidor em 2,9 s, título ainda com 14% de opacidade. Confirmar no PageSpeed | Quem vem do Instagram no 4G fecha antes de ler |
| Q5 | Chat abre sozinho no computador e cobre o título | Print da home em 800 px | Primeira coisa que a pessoa vê é um robô, não a oferta |
| Q6 | Sem GA4 e sem pixel da Meta, só a tag do Google Ads | HTML da home | Não dá para fazer remarketing de quem veio do Instagram |
| Q7 | Dois commits do chat estão só em produção, fora do GitHub | memória `project-site-4core-publico` | O próximo deploy pela `main` volta o chat quebrado. **Resolver o push 403 antes de tudo** |

## 4. Por que parece genérico

1. **Não tem gente.** A 4Core é de quatro sócias e o nome vem disso, mas o site não
   mostra um rosto. Todo concorrente mostra relógio de ponto; ninguém mostra quem
   instala e atende. A gente já aprendeu no Instagram: o engajamento da 4Core é seis
   vezes o da Secullum (2,36% x 0,36%, benchmark de 16/11/2026), e o que puxa é gente
   de verdade.
2. **Não tem prova.** Nenhum cliente, logo, depoimento, foto de instalação, número de
   empresas atendidas ou tempo de casa. "Auditoria mensal", "integridade de dados" e
   "capacitação estratégica" são promessas, não prova.
3. **O texto tem cara de IA.** "Bomba relógio ou blindagem jurídica", "sangra
   silenciosamente", "ralo anual", "onde o mercado falha, nós entregamos". Isso é o
   que todo site gerado por IA diz.
4. **Promete demais.** "100% conformidade garantida", "elimina riscos trabalhistas",
   "zera as perdas de R$ 25.000 já no primeiro ano". Gestor de RH desconfia, e é
   promessa que pode virar problema. A multa de "até R$ 6 mil por funcionário" precisa
   de fonte na página ou sai.
5. **Fala de produto que é da Topdata.** O hero é o leitor facial TopPonto e a seção de
   integrações fala do TopPonto. A Topdata é fornecedora e concorrente ao mesmo tempo:
   o site precisa vender o que só a 4Core faz (instalar, configurar, integrar com a
   folha e atender em Curitiba), não o equipamento.
6. **Pede coisa demais.** Na home há seis chamadas diferentes: diagnóstico, WhatsApp,
   calculadora, checklist, avaliação gratuita e chat. Quem chega não sabe qual clicar.
7. **Não fala onde atende.** Curitiba aparece só no rodapé. Para quem compra relógio
   de ponto, atendimento local e técnico que vai até a empresa pesa.

## 5. O plano

Ordem pensada para cada fase destravar a próxima. Prazo em semanas corridas a partir
do ok.

### Fase 0: destravar e medir (semana 1)

Sem isso, nenhuma mudança depois pode ser avaliada.

1. Resolver o push do repositório (conta `CodeAndressa` x `techsoares`) e subir os
   dois commits que só existem em produção.
2. Pôr `NEXT_PUBLIC_SITE_URL=https://www.4core.site` na Vercel e trocar o padrão no
   código; conferir robots, sitemap e canonical.
3. Cadastrar o site no Google Search Console e enviar o sitemap.
4. Registrar o clique de WhatsApp em **todos** os botões (flutuante, hero, rodapé, chat)
   e disparar a conversão do Google Ads também nesse clique.
5. Pôr GA4 e pixel da Meta (com o aviso de cookies que já existe na política).
6. Apagar os eventos falsos de março do Supabase (ou marcar como teste) e tirar a
   rota `/api/analytics/populate` de produção, para o painel `/admin` mostrar a verdade.
7. Número de WhatsApp com mensagem pronta por página ("Vim pelo site, página de
   catracas"), para a equipe saber de onde veio cada conversa.
8. Perguntar às sócias: **quantos clientes deste ano chegaram pelo site?** Sem esse
   número, o ponto de partida é "não sabemos".

**Meta da fase:** em 30 dias, saber quantas pessoas clicam no WhatsApp e quantas
mandam formulário. Hoje é zero medido.

### Fase 1: a home com cara de 4Core (semanas 2 e 3)

1. **Hero com as sócias.** Foto real da equipe (Larissa e Thay na frente da TV com o
   logo já existem em `reels/trabalho/fotos/`), sem quadro de vídeo, sem IA, sem
   Fortini. Confirmar com elas quem pode aparecer antes de usar a foto "todas juntas".
2. **Título que diz o que é, para quem e onde.** Exemplo para testar:
   "Relógio de ponto instalado, configurado e integrado à sua folha. Em Curitiba e
   região, com quem atende o telefone." Subtítulo com o que só a 4Core faz.
3. **Um botão principal só:** WhatsApp com mensagem pronta. Formulário curto como
   segunda opção (nome, WhatsApp, número de funcionários). Tirar e-mail obrigatório e
   o campo "como podemos ajudar".
4. **Hero sem animação de entrada.** O título aparece na hora; animação só abaixo da
   dobra. Chat abre só quando a pessoa clica, também no computador.
5. **Texto reescrito sem cara de IA**, sem "100% garantido" e sem número sem fonte.
   Passar pela skill `anti-ai-writing` e pela regra de não usar travessão.
6. **Cortar a home pela metade.** Ficam: hero, "como funciona em 3 passos" (visita,
   instalação, acompanhamento do fechamento), soluções, prova, perguntas, contato.
   Calculadora e checklist saem da home e viram páginas próprias.

### Fase 2: prova (semanas 3 e 4, depende das sócias)

1. **3 casos reais curtos**: segmento, número de funcionários, o problema, o que foi
   instalado, o antes e depois em uma frase. Com autorização do cliente ou sem nome.
2. **Logos de clientes** que autorizarem.
3. **Fotos de instalação** de verdade (o relógio na parede do cliente, a equipe
   configurando). Pedir às sócias que fotografem as próximas 5 instalações.
4. **Avaliações do Google** no site, o que exige o Perfil da Empresa no Google
   ativo e pedir avaliação a cada cliente satisfeito.
5. **Faixa de preço** ("a partir de" ou "de R$ X a R$ Y por mês para até N
   funcionários"). Quem pesquisa relógio de ponto compara preço; esconder tudo afasta.

### Fase 3: ser achada (mês 2 em diante)

1. **Perfil da Empresa no Google** completo (Curitiba, categoria, fotos, horário,
   link com UTM). Para serviço local é o que mais traz contato.
2. **Páginas por intenção de busca local**: "relógio de ponto em Curitiba",
   "instalação de catraca em Curitiba", "ponto eletrônico para condomínio",
   "ponto para restaurante". Uma por semana, escritas por gente, com foto real.
3. **Instagram leva para página própria**: `4core.site/insta` com a oferta da semana
   e UTM. Hoje o Instagram é a origem que mais traz gente além do Google, e a esteira
   de conteúdo vai aumentar esse volume.
4. **Google Ads só depois da Fase 0 e da Fase 1**: hoje o anúncio cairia numa página
   que não mede clique de WhatsApp e demora a abrir. Começar pequeno, só termos com
   "Curitiba" e "instalação".
5. **Material rico com sentido:** o checklist da Portaria 671 vira página própria
   (`/materiais/checklist-portaria-671` hoje teve 3 visitas), divulgada no Instagram
   e no LinkedIn, e o lead entra numa sequência curta de e-mail pelo Resend.

### Fase 4: rotina de melhoria (contínua)

- **Uma mudança por vez**, medida por 2 a 4 semanas, como já decidido no plano de
  marketing. Com o volume atual, só diferença grande e persistente vale; não tirar
  conclusão de 1 ou 2 leads.
- **Painel semanal no ERP**: visitantes, cliques no WhatsApp, formulários, origem.
  Os dados já caem no Supabase que o ERP lê.
- **Toda conversa de WhatsApp vira lead no ERP** com a origem, para fechar a conta de
  "o site trouxe quanto de venda".

## 6. O que a gente já aprendeu e entra aqui

| Aprendizado | De onde veio | Como entra no site |
|---|---|---|
| Foto real da equipe, nunca quadro de vídeo ou IA | reprovação dos posts em 30/11/2026 | Hero e "quem somos" com foto de verdade |
| Nada de Fortini | pedido de 30/11/2026 | Conferir toda foto e texto, inclusive "a união de quatro profissionais" |
| O que engaja é a 4Core, não o equipamento | benchmark de 16/11/2026 (2,36% x 0,36% da Secullum) | Vender a equipe e o atendimento, não o leitor facial |
| Topdata é fornecedora e concorrente | esteira de marketing | Não usar o produto como bandeira da marca |
| Humano no meio, IA só no volume | plano do exército de marketing (17/11/2026) | Texto do site revisado por gente; chat ajuda, não abre sozinho |
| Número sempre com fonte, sem promessa exagerada | regra geral dela | Sai "100% garantido" e "zera perdas"; multa só com fonte |
| Sem cara de IA e sem travessão | skills de escrita e regra dela | Reescrever todo o texto da home |
| Referência visual: foto cheia e título grande | cta.gallery (04/12/2026) | Hero com foto da equipe e uma frase grande |
| Medir antes de mexer | dados de março inflados no painel | Fase 0 vem antes de tudo |

## 7. O que preciso das sócias

1. Quantos clientes deste ano vieram do site, do Instagram, de indicação.
2. Quem pode aparecer em foto no site e autorização de uso de imagem.
3. 3 clientes que topam virar caso (com ou sem nome) e logos autorizados.
4. Faixa de preço que pode ir para o site.
5. Acesso ao Perfil da Empresa no Google (ou criar um).
6. Se o anúncio do Google (tag `AW-17861688846`) está rodando e quanto custa por mês.

## 8. Como saber se deu certo

| Indicador | Hoje | Meta em 90 dias |
|---|---|---|
| Visitantes por mês | ~90 (jul a nov/2026) | 400 |
| Cliques no WhatsApp por mês | 0 medido | 20 |
| Formulários por mês | 0 | 5 |
| Taxa de contato (WhatsApp + formulário / visitantes) | 0 medida | 5% |
| Clientes fechados vindos do site | não medido | começar a medir e chegar a 2 |

As metas são chute inicial para ter direção; revisar depois de 30 dias de medição
real da Fase 0.

## 9. Andamento

- **11/12/2026, Fase 0 no ar** (commits `0d3268a` e `64dc8b8` em `CodeAndressa/4Core_Site`):
  commits do chat recuperados do deploy de produção, domínio certo em robots, sitemap e
  canonical, imagem de compartilhamento, dados de empresa local, rastreio de todo clique
  no WhatsApp com a página de origem na mensagem, GA4 e pixel prontos por variável, rota e
  botão de dados falsos removidos. Falta: apagar os eventos falsos (aguarda ok), Search
  Console, IDs de GA4 e Meta, perguntas às sócias.
- **11/12/2026, home nova em prévia** (branch `redesign-home-mobile`): celular primeiro,
  componentes e transições da SoaresLab (Botão Brilho, palavras que sobem, texto que
  acende, faixa, linha do tempo, carrossel, antes e depois), fotos da Larissa e da Thay.
  Não está no ar.
