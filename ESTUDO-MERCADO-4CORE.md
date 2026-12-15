# Estudo de mercado para reposicionar o 4core.site

Pesquisa feita em 11/12/2026. Complementa o `PLANO-SITE-4CORE.md` (diagnóstico, Fase 0 a 4,
números do Supabase) e o `docs/prospeccao.md` (ICP da prospecção ativa); não repete o que está lá.

Como ler os números: todo número tem fonte e data. Quando a fonte é a própria empresa (o site
dela), está escrito "declara". Onde não achei dado, está escrito que não achei.

Limites desta pesquisa:
- **Não deu para ver a página de resultados do Google nem o Google Maps ao vivo.** Os dois
  bloqueiam leitura automática e não tentei contornar. O que está na seção 3 sobre "o que
  aparece no topo" vem de buscadores de pesquisa e de um teste no estilo de IA; vale conferir à
  mão (roteiro no fim da seção 3).
- **Notas e quantidade de avaliações no Google dos concorrentes não foram vistas**, pelo mesmo
  motivo. A tabela tem a coluna marcada "a conferir".
- **Volume de busca não foi medido.** Os termos vêm do autocompletar do Google (mostra o que
  as pessoas digitam, não quantas vezes). O volume se confere no Planejador de Palavras-chave
  da conta de anúncios que já existe (tag `AW-17861688846`) e, depois da Fase 0, no Search Console.

---

> **Correção de 11/12/2026 (Andressa):** a 4Core não faz visita técnica, o próprio cliente instala e configura o relógio com orientação da equipe pelo WhatsApp, e depois há suporte quando o cliente chama. A 4Core **não** acompanha o fechamento do ponto todo mês. Por isso o posicionamento "acompanhado no fechamento, todo mês" (4.1), a página /fechamento-de-ponto e a mensagem 3 de 4.2 não valem. O site usa: "Relógio de ponto facial, sistema e suporte numa mensalidade só", com implantação guiada pelo WhatsApp.

## 0. O achado principal

1. **A 4Core não aparece em lugar nenhum.** Busquei "4Core relógio de ponto Curitiba" e
   "qual empresa instala relógio de ponto em Curitiba" em dois buscadores de pesquisa. Os
   resultados trouxeram Topdata, Bateponto, Relotron, Tecnoponto e páginas de empresas de São
   Paulo e do Rio Grande do Sul que fingem ser locais. Nenhum citou a 4Core. A página de
   revendas da Topdata para Curitiba também não cita a 4Core
   ([Topdata Curitiba](https://www.topdata.com.br/relogio-ponto-catracas/curitiba/)).
2. **Ninguém em Curitiba vende o acompanhamento do fechamento do mês.** Todos os
   concorrentes locais vendem equipamento, software e no máximo instalação e suporte. "Fechar
   o ponto junto com o cliente todo mês" é o espaço vazio. É o que a 4Core já faz.
3. **Os concorrentes locais são fracos no site**: quase nenhum mostra preço, prova verificável,
   área de atendimento ou perguntas frequentes. Quem ocupa a busca por conteúdo são empresas
   de fora com páginas de cidade geradas em série. Uma empresa de Curitiba com página clara, preço
   de entrada, fotos reais e avaliações no Google tem espaço para ganhar.
4. **Há um gatilho com data marcada: o fim da escala 6x1.** A Emenda Constitucional que reduz a
   jornada passa a valer em 16/12/2026 (42 horas semanais) e em 16/12/2027 (40 horas), segundo
   [Buk](https://www.buk.com.br/blog/fim-da-escala-6x1-o-que-falta-para-valer) e
   [SpaceMoney](https://www.spacemoney.com.br/economia/legislacao/pec-escala-6x1-promulgada-transicao).
   Toda empresa com escala vai ter de mexer na configuração do ponto. Atenção: notícia de
   10/12/2026 diz que a PEC do ajuste fiscal, em votação no Senado, muda parte das regras de
   folga ([O Tempo](https://www.otempo.com.br/politica/2026/12/10/pec-do-ajuste-fiscal-tira-de-uma-das-duas-folgas-da-6x1-o-status-de-descanso-remunerado)).
   Conferir o texto final no Diário Oficial antes de publicar qualquer coisa com regra detalhada.

---

## 1. Clientes potenciais

### 1.1 O tamanho do mercado em Curitiba

| Dado | Número | Fonte e data |
|---|---|---|
| Estabelecimentos ativos em Curitiba | 484.075 | Receita Federal, base de 19/11/2026, via [Oportunidados](https://oportunidados.com.br/empresas/parana/curitiba) |
| ... dos quais MEI | 188.650 (39,0%) | mesma fonte |
| ... microempresa / pequeno porte / médio e grande | 394.585 / 23.676 / 65.814 | mesma fonte (porte da Receita, que é por faturamento, não por funcionários) |
| Micro e pequenas empresas ativas, com MEI | 423.849 | Sebrae, citado no Manual do Empreendedor da Prefeitura de Curitiba, 2026 ([PDF](https://mid.curitiba.pr.gov.br/2026/00466027.pdf)) |
| Condomínios prediais (CNAE 81.12-5/00) | 9.202 | Oportunidados, base Receita 19/11/2026 |
| Transporte rodoviário de carga municipal (CNAE 49.30-2/01) | 7.230 | mesma fonte |
| Serviços advocatícios (CNAE 69.11-7/01) | 8.248 | mesma fonte |
| Empresas abertas em 2025 / baixadas em 2025 | 87.344 / 48.637 | mesma fonte |
| Empregos com carteira criados em Curitiba, jan a out/2026 | 17.834, dos quais 14.605 em serviços | Novo Caged, via [Gazeta do Paraná](https://gazetadoparana.com.br/publico/curitiba-registra-saldo-de-178-mil-empregos-formais-entre-janeiro-e-outubro) (as notas mensais divergem entre si; confirmar no painel do Caged) |
| Organizações contábeis no Paraná | mais de 8 mil (e mais de 35 mil profissionais) | [Resolução CRCPR 879/2026](https://www3.crcpr.org.br/crcpr/conteudo/Resolucao-CRCPR-879-2026-Unidades-Representativas.pdf) |

**Quantas empresas de Curitiba têm 10, 20 ou 50 funcionários: não achei esse recorte
publicado.** O dado existe na RAIS por município (painel PDET do Ministério do Trabalho), mas não
em página aberta. Como referência nacional, a RAIS 2025 conta, no Brasil, 409.651
estabelecimentos com 10 a 19 empregados, 233.062 com 20 a 49, 73.537 com 50 a 99 e 40.130 com
100 a 249 ([Sumário Executivo RAIS 2025, tabela 19](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/sumario-executivo_rais-2025.pdf)).
Próximo passo para ter o número de Curitiba: consultar a RAIS no PDET filtrando o município, ou
usar a Casa dos Dados que a prospecção já usa (lá o porte é por faturamento, então serve só como
aproximação).

### 1.2 Porte que compra e por quê

- **Regra da lei:** o registro de entrada e saída é obrigatório para estabelecimentos com **mais de
  20 trabalhadores** (CLT, art. 74, § 2º, redação da Lei 13.874/2019;
  [Planalto](https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm)). Antes de 2019 era
  mais de 10.
- **Regra do processo:** a Súmula 338 do TST põe no empregador o ônus de provar a jornada, e
  cartão de ponto com horários sempre iguais ("britânico") não vale como prova
  ([Guia Trabalhista](https://www.guiatrabalhista.com.br/tematicas/sumula-338-tst-horas-extras.htm);
  [Migalhas](https://www.migalhas.com.br/depeso/285335/validade-do-controle-de-ponto-britanico-manual)).
  Horas extras foi o assunto que mais gerou ação trabalhista no Brasil em 2025
  ([Diário do Comércio](https://diariodocomercio.com.br/legislacao/horas-extras-lideram-acoes-trabalhistas-ano-recorde/);
  [Conjur, 06/04/2026](https://www.conjur.com.br/2026-abr-06/horas-extras-lideram-acoes-trabalhistas-e-parte-das-disputas-comeca-na-conta-errada//?print=1)).
- **O que isso quer dizer para a 4Core:**
  - **De 21 a cerca de 100 funcionários** é o miolo: a empresa é obrigada, sente o peso do
    fechamento, e quase nunca tem um RH só para ponto. É onde "a gente acompanha o fechamento"
    vale mais.
  - **De 5 a 20 funcionários** não é obrigada. Compra para ter prova em processo, para acabar
    com a folha de papel ou porque o contador pediu. A mensagem é outra: organização e proteção,
    nunca "você é obrigado". Os planos da proposta comercial atual (até 10 e até 30
    colaboradores) já miram esse começo.
  - **Acima de 100** a disputa é com Secullum, Pontomais, Ahgora e revendas grandes, com
    licitação e TI do cliente no meio. Dá para atender, mas não é onde o site deve mirar.

### 1.3 Perfis prioritários (Curitiba e região metropolitana)

A prospecção ativa já usa saúde, transporte e logística, facilities, segurança, limpeza e
operações por turno. Para o **site** (quem procura sozinho), a ordem sugerida é esta:

| # | Perfil | Por que compra | Quem decide | Gatilho típico | O que oferecer |
|---|---|---|---|---|---|
| 1 | **Empresa de serviço com escala e turno** (clínica, laboratório, casa de repouso, restaurante, padaria, mercado de bairro, academia), 15 a 80 funcionários | Escala, folga, adicional noturno e banco de horas dão erro no fechamento | Dono ou sócio; gerente administrativo | Fim da 6x1 (16/12/2026), ação trabalhista de ex-funcionário, crescimento da equipe | REP-P facial + TopPonto + configuração de escalas + fechamento acompanhado |
| 2 | **Condomínio** (9.202 CNPJs em Curitiba) | Portaria, zeladoria e limpeza próprias têm ponto; acesso de moradores e prestadores | Síndico (morador ou profissional), administradora, conselho, aprovação em assembleia | Troca de portaria, tag clonada, incidente, previsão orçamentária do ano | Catraca ou leitor facial, controle de acesso, ponto dos funcionários, bastão de ronda |
| 3 | **Terceirizada de limpeza, portaria e vigilância** | Funcionário trabalha no posto do cliente; tomador exige comprovação | Gerente de operações, DP, dono | Contrato novo, exigência do tomador, fiscalização de contrato público | Ponto pelo celular com local, QR Code no posto, bastão de ronda |
| 4 | **Indústria, distribuidora e transportadora da RMC** (CIC, São José dos Pinhais, Araucária, Pinhais, Colombo) | Portaria, catraca, motoristas com jornada externa | Gerente de RH/DP, facilities, dono | Relógio velho quebrado, troca de sistema, auditoria de cliente grande | Catraca, REP-P, app para motorista, integração com folha |
| 5 | **Escritório e serviço profissional** (advocacia, engenharia, agência), 10 a 30 pessoas | Híbrido e home office; não quer aparelho na parede | Sócio-administrador | Contador pedindo espelho de ponto, primeiro processo | Ponto web e celular, sem equipamento |

Escolas e academias aparecem nas buscas por "catraca facial" (seção 3). Vale uma página de
catraca para esses dois, mas não como perfil principal do site.

### 1.4 Gatilhos de compra, do mais forte ao mais fraco

1. **Fim da escala 6x1** (vale a partir de 16/12/2026, 42 h; 40 h em 16/12/2027; fontes na seção 0).
   Muda escala, folga e cálculo de hora. Quem já tem ponto precisa reconfigurar; quem anota no
   papel vai ter o primeiro mês confuso.
2. **Ação trabalhista** (dele ou de um conhecido). Horas extras lideram as ações em 2025.
3. **Relógio velho quebrado ou sem peça.** O autocompletar do Google traz "conserto de relogio
   ponto em curitiba" e "assistencia tecnica relogio ponto henry em curitiba". É porta de entrada:
   quem procura conserto é cliente de troca.
4. **Passar de 20 funcionários** (passa a ser obrigatório) ou abrir uma segunda unidade.
5. **Portaria 671/2021 e as siglas REP-C, REP-A e REP-P.** A dúvida existe ("rep-c rep-a ou
   rep-p", "rep-p o que é", "relógio de ponto homologado pelo ministério do trabalho" no
   autocompletar), mas a portaria é de 2021: hoje ela é mais dúvida do que urgência. Resumo
   do que muda: REP-C é o aparelho fixo, com registro do fabricante e atestado técnico; REP-A
   precisa de acordo ou convenção coletiva; REP-P é o programa (nuvem ou servidor) com
   registro no INPI ([Guia Trabalhista, perguntas e respostas](https://www.guiatrabalhista.com.br/tematicas/portaria-671-2021-perguntas-e-respostas.htm);
   [Contábeis](https://www.contabeis.com.br/noticias/69491/controle-de-ponto-eletronico-o-que-muda-com-a-portaria-671-21/)).
   Conferir com o texto oficial antes de publicar.
6. **Troca de sistema** por suporte ruim. Exemplo público: reclamação de julho/2026 no Reclame
   Aqui contra o atendimento da revenda Secullum de Curitiba
   ([Reclame Aqui](https://www.reclameaqui.com.br/secullum-softwares/insatisfacao-com-o-atendimento-da-revenda-bateponto-curitiba_3lD71S3n3Wqi1fPh/)).
   É um caso só, não prova de padrão, mas mostra que suporte local é o que pesa.
7. **Condomínio:** assembleia de fim de ano e previsão orçamentária, troca de empresa de portaria.

### 1.5 Dores e dúvidas que esse público pesquisa

Tiradas do autocompletar do Google em 11/12/2026 (o que as pessoas digitam, sem volume):

- **Obrigação:** "ponto eletronico obrigatorio a partir de quantos funcionarios", "ponto
  eletronico pelo celular é legal", "relógio de ponto cartográfico é permitido".
- **Preço:** "quanto custa um relógio de ponto facial", "relógio de ponto facial preço",
  "relogio de ponto sem mensalidade" (aparece em cinco variações), "locação de relogio de ponto facial".
- **Escolha:** "melhor relogio de ponto para pequena empresa", "relógio de ponto facial
  homologado", "relógio de ponto topdata facial", "relógio de ponto control id".
- **Rotina:** "fechamento de ponto dia 20", "dia 25", "dia 15", "banco de horas negativo pode ser
  descontado", "espelho de ponto precisa ser assinado".
- **Manutenção:** "conserto de relogio ponto em curitiba", "manutenção relogio de ponto topdata".
- **Condomínio:** "controle de acesso facial condomínio", "controle de acesso condomínio tag",
  "controle de acesso portaria condomínio".
- **Ronda:** "bastão de ronda como funciona", "bastão de ronda topdata", "bastão de ronda preço",
  "controle de ronda por qr code", "relogio de ponto para vigia noturno".

**Objeção de preço a tratar de frente:** o público procura "sem mensalidade" e há concorrente que
vende "sem fidelidade" (Repnit, RJ). A proposta da 4Core é mensal com fidelidade mínima de 12
meses (R$ 250/mês até 10 colaboradores e R$ 290/mês até 30, com relógio, software, instalação e
suporte; `contratos/Proposta comercial 4CORE - Planos mensais.pdf`). O site precisa explicar por
que o mensal sai melhor que comprar o aparelho (manutenção, troca, sistema e fechamento
incluídos) antes que a pessoa pergunte.

### 1.6 Contabilidade como canal de indicação

- **Por que funciona:** quem calcula a folha das empresas pequenas é o escritório contábil, e é ele
  quem recebe o espelho de ponto atrasado e errado no dia do fechamento. O escritório tem dor
  própria e muitos clientes com o mesmo problema.
- **O mercado já usa:** a Pontomais mostra cases de uma assessoria e de um escritório contábil na
  home ([Pontomais](https://pontomais.com.br/)); a Sólides tem programa de indicação e revenda para
  escritórios de contabilidade (citado em busca; não abri a página do programa).
- **Tamanho:** mais de 8 mil organizações contábeis no Paraná (CRC-PR, 2026). Número só de
  Curitiba não achei.
- **O que a 4Core pode oferecer ao contador** (decidir com as sócias antes de pôr no site):
  1. o ponto do cliente chega fechado e conferido no dia combinado, no formato que o sistema de
     folha do escritório lê (confirmar quais formatos o TopPonto exporta);
  2. um contato só para resolver divergência;
  3. comissão ou benefício por indicação, se as sócias quiserem.
- **No site:** uma página "Para escritórios de contabilidade" com esses três pontos e um botão de
  WhatsApp próprio ("Sou contador e quero indicar um cliente").

---

## 2. Concorrentes

### 2.1 Locais (Curitiba e região metropolitana)

Análise feita abrindo o site de cada um em 11/12/2026. "Declara" = afirmação do próprio site.

| Empresa | Onde | O que vende | Primeira tela e oferta | Como leva ao contato | Preço | Prova social | Google (nota/avaliações) | Ponto fraco que a 4Core explora |
|---|---|---|---|---|---|---|---|---|
| **Tecnoponto** ([tecnoponto.com](https://www.tecnoponto.com/)) | Curitiba (Capão da Imbuia) | Relógios (marca própria e EVO), catracas faciais, Secullum, bastão de ronda, suprimentos, loja online | Sem título de oferta; botão "Loja online". Organiza por segmento | Telefone 0800 e fixo, e-mail. **Sem WhatsApp e sem formulário** na home | Não na home (loja online à parte) | Logos de clientes; perfis de terceiros repetem que é "a maior e mais tradicional" de Curitiba (autodeclarado) | a conferir | Sem WhatsApp, link de produto que não abre, erros de português, blog vazio. É grande, mas o site não conversa |
| **Bateponto** ([bateponto.com.br](https://www.bateponto.com.br/)) | Curitiba | Relógios Control iD e Henry, Secullum em planos, instalação, treinamento, ronda | "Uma solução inteligente"; botão "Pedir orçamento no WhatsApp" | WhatsApp comercial e WhatsApp de suporte separados, telefone, formulário | Não | Declara atuar desde 1987; logos de clientes repetidos; parceria Control iD, Secullum, Henry | a conferir. Há uma reclamação pública de jul/2026 sobre o atendimento ([Reclame Aqui](https://www.reclameaqui.com.br/secullum-softwares/insatisfacao-com-o-atendimento-da-revenda-bateponto-curitiba_3lD71S3n3Wqi1fPh/)) | Sem área de atendimento, sem FAQ, sem depoimento. O melhor concorrente local em contato; perde em prova e em conteúdo |
| **Sollus Tecnologia** ([sollustecnologia.com](https://www.sollustecnologia.com/)) | Rede com 5 unidades, uma em Curitiba (Portão) | Ponto, acesso, catracas, crachás, locação, Henry, Control iD, Secullum | "Soluções em controle de ponto, acesso e identificação"; botão "Solicitar orçamento" que abre o WhatsApp | WhatsApp | Não | Declara 28 anos, 5 unidades, 4 estados; logos de parceiros; seção de clientes vazia | a conferir | Texto genérico, links para "#", seção "Nossos clientes" sem cliente. Não fala de Curitiba |
| **Relotime** ([relotime.com.br](https://www.relotime.com.br/)) | Curitiba | Relógios biométricos e cartográficos, sirenes, suprimentos, software, assistência | "Bem-vindo ao site"; banner da Portaria 1510 (já revogada pela 671) | Telefones e formulário. Sem WhatsApp | Não | Nenhuma | a conferir | Site antigo, fala de portaria revogada, sem prova nem endereço |
| **Relotron** ([relotron.com.br](https://www.relotron.com.br/)) | Curitiba (Jardim das Américas) e Blumenau | Relógios informatizados e cartográficos, catracas, bobinas, backup do ponto | Só o título com palavras-chave | Dois WhatsApps, quatro e-mails, telefone. Sem botão | Não | Nenhuma ("Copyright 2012") | a conferir | Visual de 2012, sem CTA. Aparece nas buscas porque o título tem "Curitiba" |
| **ISF Segurança Eletrônica** ([isf.com.br/controle-de-acesso-curitiba](https://isf.com.br/controle-de-acesso-curitiba/)) | Curitiba | Controle de acesso (biometria, cartão, facial), fechaduras, alarme, câmeras | "Controle de Acesso em Curitiba" + "Atende Curitiba e RMC" + "Orçamento gratuito" | Formulário (promete resposta em 2 h), WhatsApp, telefone | Não | Declara 35+ anos, 30 mil atendimentos, 5 mil clientes; sem depoimento | a conferir | Não faz ponto. Concorre em catraca e acesso de condomínio. Boa página local, prova genérica |
| **Rotec Relógios de Ponto** ([rotecrelogios.com.br](https://rotecrelogios.com.br/landingpage/)) | São José dos Pinhais (sede), Itajaí, interior de SP | Control iD (iDClass, iDFace), software RHiD | "Monitore o registro de ponto dos seus colaboradores"; "Quero um orçamento" | Formulário, WhatsApp, telefones por cidade | Não | Declara 22 ou 23 anos (o site diverge); usa "200 mil clientes" que é número da Control iD | a conferir | Número do fabricante usado como se fosse da revenda; sem caso; sem FAQ |
| **Sonoda Ponto** ([sonodaponto.com.br](https://sonodaponto.com.br/)) | Nacional, com escritório no Paraná | Ponto web e app próprios, venda e aluguel de REP (Secullum, Control iD, Dimep, EVO, Topdata), módulos de RH | "Controle de ponto digital para empresas"; "Receber cotação em minutos"; teste grátis de 15 dias | Telefone, formulário que pede CNPJ, "ligamos para você". Sem WhatsApp visível | Não na home | Declara 280 mil clientes, notas 4,6 nas lojas de aplicativo, logos de grandes empresas, vídeos de clientes | a conferir | Escala nacional e prova forte, mas atendimento por telefone em horário comercial, promessa sem base ("economize até 60% da folha"), botões que não levam a lugar nenhum |
| **Topdata** ([topdata.com.br](https://www.topdata.com.br/)) | Curitiba (BR-277, fabricante) | Relógios, catracas, leitores faciais, bastão de ronda, TopPonto Web | "Vamos modernizar o controle de ponto e acesso da sua empresa?"; "Solicite já uma proposta"; teste de 30 dias do TopPonto | Formulário de proposta, telefone | Não | Declara 30+ anos, 500+ revendedores, 200 mil produtos instalados, 50 países | a conferir | É fornecedora da 4Core e capta lead direto com página "em Curitiba". Não instala nem acompanha fechamento. **A 4Core precisa estar na lista de revendas dela** |
| Madis Rodbel, Unatech | Curitiba (Centro; Parolin) | Ponto e acesso (Madis); catracas, portões, interfones (Unatech) | Só achei em diretório ([Telelistas](https://www.telelistas.net/pr/curitiba/catracas)) | Diretório | Não | Nenhuma visível | a conferir | Sem site próprio encontrado; só presença em listas |

**Empresas de fora que ocupam a busca de Curitiba com páginas geradas em série.** Não são
concorrentes de atendimento, mas tomam lugar no Google e nas IAs:
[Insoft4](https://www.insoft4.com.br/artigos/como-escolher-relogio-ponto-empresa-curitiba) (sede em
Sapiranga, RS; artigo "de Curitiba" com estatística sem fonte e versões iguais para outras
cidades), [Dataponto](https://www.dataponto.com.br/relogios-de-ponto/instalacao-de-relogios-de-ponto/instalacao-de-relogio-de-ponto-digital/empresa-de-instalacao-de-relogio-de-ponto-para-construcao-civil-metropolitana-de-curitiba)
(Osasco, SP), [Timertech](https://www.timertech.com.br/instalacao-de-relogio-de-ponto.php)
(SP e MG) e [Rep Relógios](https://www.reprelogios.com.br/loja-relogio-ponto) (SP), todas com
listas de centenas de cidades. A Insoft4 chega a convidar para demonstração "no Jardim Botânico",
sem endereço em Curitiba.

**Referências boas de fora (para copiar padrão, não texto):**
[Araponto](https://araponto.com.br/) (Araraquara, SP): mostra preço de cada relógio, nota do
Google na página (declara 5,0 com 41 avaliações), depoimentos com data e páginas próprias para
"quanto custa" e "é obrigatório?". [Repnit](https://www.repnit.com/) (Niterói, RJ): FAQ sobre
cancelamento e a promessa "sem fidelidade".

### 2.2 Nacionais de software e fabricantes

| Marca | Como se posiciona (primeira tela) | Contato | Preço no site | Prova social declarada | O que significa para a 4Core |
|---|---|---|---|---|---|
| **Secullum** ([site](https://www.secullum.com.br/)) | Sistema de gestão de pessoas que "faz o RH fluir" | Teste de 15 dias, especialista, WhatsApp | Não | 27+ anos, selos GPTW e Top of Mind | Vende por revendas (há área do revendedor). Em Curitiba as revendas são Bateponto, Tecnoponto, Sollus. Concorre com TopPonto |
| **Tangerino** | Desde abr/2022 é da Sólides ([NeoFeed](https://neofeed.com.br/startups/solides-vai-as-compras-e-faz-1a-aquisicao-depois-de-aporte-de-r-530-milhoes/)); o site não abriu nesta pesquisa (erro de certificado) | n/d | n/d | Com a compra, as duas passaram de 20 mil clientes (NeoFeed, 2022) | Mesmo grupo da Sólides |
| **Sólides Ponto** ([site](https://solides.com.br/ponto/)) | "Economize tempo e dinheiro" com o ponto digital | Agendar demonstração | **Sim: a partir de R$ 149,90/mês** | +55 mil clientes | Põe preço na primeira dobra. Referência de que mostrar preço é normal no setor |
| **Pontomais (VR)** ([site](https://pontomais.com.br/)) | "Gestão de jornada intuitiva, segura e transparente" | Proposta e **WhatsApp** | Não | 99,8% de disponibilidade; cases de assessoria e escritório contábil | Usa contabilidade como prova. WhatsApp é padrão até no nacional |
| **Oitchau** ([site](https://www.oitchau.com.br/)) | "Controle de ponto e escalas com as horas já calculadas" | Comece grátis, sem cartão | Página "Ver preços" | Nota 4,8 em 4.000+ avaliações, ~500 mil usuários | Melhor título do setor: promete o resultado (horas calculadas), não a ferramenta |
| **Ahgora** | O domínio redireciona para a TOTVS | n/d | n/d | n/d | Mira empresa média e grande |
| **Control iD** ([site](https://www.controlid.com.br/)) | Fabricante (SP), carrossel de produto | WhatsApp, "Torne-se um revendedor" | Não | ISO 9001, MTE, Inmetro | Abastece metade das revendas locais |
| **Henry** ([site](https://www.henry.com.br/)) | "Quer comprar nossos produtos? A Henry liga para você" | Receber ligação, orçamento | Não | Não mostra | Fabricante com telefone 41; vende direto e por revenda |
| **Dimep** | Não abri o site nesta pesquisa | | | | Revendida pela Sonoda e por revendas da RMC |
| **Topdata** | ver tabela local | | | | Fornecedora e concorrente ao mesmo tempo |

**Leitura:** os nacionais disputam o **software**. Eles têm teste grátis, nota em loja de
aplicativo e, alguns, preço. Nenhum instala na parede, configura escala no local e fecha o mês
com o cliente. A 4Core não ganha deles em software; ganha na parte que eles não fazem.

---

## 3. Busca e IAs

### 3.1 Termos prioritários, por intenção

Fonte: autocompletar do Google (pt-BR, Brasil) em 11/12/2026, mais títulos das páginas
concorrentes que aparecem nas buscas. Volume a medir no Planejador de Palavras-chave.

| Intenção | Termos | Página da 4Core que responde |
|---|---|---|
| **Contratar em Curitiba** (maior valor) | relógio de ponto curitiba; ponto eletrônico curitiba; empresas de controle de acesso em curitiba; controle de acesso curitiba; instalação de relógio de ponto; relógio ponto são josé dos pinhais | Home e páginas locais |
| **Conserto e troca** | conserto de relógio ponto em curitiba; assistência técnica relógio ponto henry em curitiba; manutenção relógio de ponto topdata | Página de manutenção e troca |
| **Preço** | quanto custa um relógio de ponto facial; relógio de ponto facial preço; relógio de ponto sem mensalidade; locação de relógio de ponto facial; bastão de ronda preço | Página de preço |
| **Obrigação e lei** | ponto eletrônico obrigatório a partir de quantos funcionários; ponto eletrônico pelo celular é legal; relógio de ponto homologado pelo ministério do trabalho; rep-c rep-a ou rep-p; relógio de ponto cartográfico é permitido | Guias |
| **Produto** | relógio de ponto facial homologado; relógio de ponto topdata facial; catraca facial; catraca para empresa; controle de acesso facial condomínio; bastão de ronda como funciona; controle de ronda por qr code | Páginas de produto |
| **Rotina do DP** | fechamento de ponto dia 20 / dia 25; banco de horas negativo pode ser descontado; espelho de ponto precisa ser assinado | Guias que levam ao serviço de fechamento |
| **Novo, com data** | fim da escala 6x1; jornada 42 horas | Guia da 6x1 |

### 3.2 O que aparece hoje

- **Nos buscadores de pesquisa** (não é o Google ao vivo): para "relógio de ponto Curitiba" e
  "qual empresa instala relógio de ponto em Curitiba" vieram a página de cidade da Topdata, a
  Bateponto, a Relotron, a Tecnoponto (por perfis no Indeed e no Crunchbase que repetem a frase
  dela), páginas de cidade geradas em série (Dataponto, Timertech, Insoft4) e diretórios
  ([OHub](https://www.ohub.com.br/anuncio/relagio-de-ponto-eletranico-50475), Telelistas,
  infoisinfo, AppLocal, ListaTudo). Para "instalação de catraca Curitiba" a ISF e diretórios.
- **A 4Core não apareceu em nenhuma das buscas**, nem buscando pelo nome.
- **Anúncios e mapa do Google: não verificados** (ver roteiro em 3.5).

### 3.3 O que faz uma empresa local ser citada por ChatGPT, Gemini, Perplexity e Claude

O que os estudos dizem (todos dos EUA, lidos em resumos de terceiros; tratar como direção, não
como regra):

- **IA cita pouca empresa local.** O índice da SOCi de 2026 (~350 mil locais) achou Gemini citando
  ~11% das empresas, Perplexity ~7,4% e ChatGPT ~1,2%, contra ~35,9% do bloco de mapa do Google
  ([resumo Lumirank](https://lumirank.ca/journal/ai-assistants-local-business-recommendations-gap);
  [Driven Metrics](https://driven-metrics.com/blog/chatgpt-local-business-recommendation-rate-2026/)).
- **De onde vem a citação:** num estudo da BrightLocal com ~1,9 milhão de citações, o site da
  própria empresa foi a fonte em 42%, o Perfil da Empresa no Google em ~28,5% e diretórios de
  avaliação vieram depois ([resumo Cited](https://cited.io/guides/how-to-get-your-business-recommended-by-chatgpt)).
  Gemini se apoia mais no site; ChatGPT mais em diretórios e fóruns
  ([Honest Visibility](https://honestvisibility.com/guides/why-ai-engines-disagree/)).
- **Avaliações contam:** empresas citadas pelo ChatGPT e pelo Perplexity tinham em média 133
  avaliações no Google, num levantamento de 10 mil empresas
  ([ChatBakers](https://chatbakers.com/blog/local-geo-ai-recommendations/)); correlação, não causa.
- **Gente usa IA e confere no Google:** 45% dos consumidores dos EUA disseram usar IA para achar
  empresa local; 75% de quem usou conferiu no Google ou no Maps antes de contatar
  ([BrightLocal 2026](https://www.brightlocal.com/research/local-consumer-review-survey/);
  [eMarketer](https://www.emarketer.com/content/shoppers-use-ai-find-local-businesses--then-double-check-on-google)).

O que o teste de 11/12/2026 mostrou na prática: a resposta montada pela busca no estilo de IA
**copiou a frase que cada empresa usa sobre si mesma** (a Tecnoponto virou "a maior e mais
tradicional de Curitiba" porque essa frase está no Indeed e no Crunchbase), puxou empresas cujo
**título de página tem "Curitiba"** e usou **diretórios**. Ou seja, para ser citada a 4Core precisa:

1. **Uma frase única e verdadeira sobre si**, repetida igual em todo lugar (site, Perfil da Empresa
   no Google, LinkedIn, Instagram, diretórios, página de revendas da Topdata). Sugestão:
   "A 4Core instala relógio de ponto, ponto pelo celular, catracas e controle de acesso em
   Curitiba e região metropolitana, configura o sistema, integra com a folha e acompanha o
   fechamento do ponto todo mês." Sem "maior", sem número inventado.
2. **Perfil da Empresa no Google completo** (categoria "fornecedor de sistema de controle de
   ponto" ou a mais próxima, área de atendimento com as cidades da RMC, serviços, fotos reais,
   horário) e **avaliações pedidas a todo cliente**, com resposta a cada uma.
3. **Nome, endereço e telefone iguais** em Bing Places, Apple Business Connect, Telelistas,
   infoisinfo, AppLocal, ListaTudo, LinkedIn e Reclame Aqui (perfil verificado). Esses
   diretórios apareceram como fonte nos testes.
4. **Entrar na lista de revendas da Topdata para o Paraná**
   ([página do Paraná](https://www.topdata.com.br/relogio-ponto-catracas-parana/)). É o site mais
   citado para "relógio de ponto Curitiba" e hoje não cita a 4Core. Pedir à Topdata.
5. **Páginas com título que diga serviço + Curitiba**, texto escrito por gente, endereço visível,
   perguntas e respostas curtas e dados estruturados (`LocalBusiness` já entrou na Fase 0; somar
   `Service`, `FAQPage` e `areaServed` com as cidades).
6. **Ser citada em lugar de terceiro:** associação comercial (ACP), Sindicato da Habitação e
   Condomínios (Secovi-PR), blogs de contabilidade de Curitiba, administradoras de condomínio.
   Uma menção real vale mais que dez páginas próprias.

### 3.4 Páginas recomendadas para o site

Prioridade 1 (as que respondem "quero contratar em Curitiba"):

| URL sugerida | Título (title) | Para quem |
|---|---|---|
| `/` | Relógio de ponto e controle de acesso em Curitiba, instalado e acompanhado todo mês | todos |
| `/relogio-de-ponto-curitiba` | Relógio de ponto em Curitiba: facial, digital e cartão, com instalação | quem já sabe o que quer |
| `/preco-relogio-de-ponto` | Quanto custa relógio de ponto: compra x mensalidade, o que está incluído | quem pesquisa preço |
| `/catraca-controle-de-acesso-curitiba` | Catraca e controle de acesso em Curitiba e região | empresa, academia, escola |
| `/controle-de-acesso-condominio-curitiba` | Controle de acesso e ponto para condomínio em Curitiba | síndico e administradora |
| `/manutencao-troca-relogio-de-ponto` | Relógio de ponto quebrou? Conserto e troca em Curitiba | quem procura conserto |
| `/fechamento-de-ponto` | Fechamento do ponto todo mês: a gente confere antes de ir para a folha | o diferencial |
| `/para-contadores` | Para escritórios de contabilidade: ponto do cliente chegando certo | canal de indicação |

Prioridade 2 (guias que viram conversa; cada um termina num botão de WhatsApp com a pergunta pronta):

| URL sugerida | Título |
|---|---|
| `/guia/fim-da-escala-6x1-ponto` | Fim da escala 6x1: o que muda no controle de ponto da sua empresa (publicar já, revisado por quem entende de DP) |
| `/guia/ponto-obrigatorio-quantos-funcionarios` | Ponto eletrônico é obrigatório a partir de quantos funcionários? |
| `/guia/rep-c-rep-a-rep-p` | REP-C, REP-A ou REP-P: qual serve para a sua empresa |
| `/guia/ponto-pelo-celular-e-legal` | Ponto pelo celular vale como registro oficial? |
| `/guia/relogio-antigo-ainda-vale` | Meu relógio de ponto antigo ainda vale? |
| `/guia/bastao-de-ronda` | Bastão de ronda: como funciona e quando vale a pena |
| `/ponto-para-clinicas`, `/ponto-para-restaurantes`, `/ponto-para-terceirizadas` | Página por segmento, uma de cada vez, só quando houver foto ou caso real daquele segmento |

Perguntas frequentes que merecem página própria (têm busca e decidem compra): obrigatoriedade
por número de funcionários; ponto pelo celular é legal; quanto custa e o que está incluso;
mensalidade x compra; o que acontece se eu cancelar; relógio antigo ainda vale; quem atende
quando o relógio para. Perguntas curtas (horário de suporte, cidades atendidas, prazo de
instalação) ficam num FAQ só, com marcação `FAQPage`.

**O que não fazer:** página de cidade em série (Pinhais, Colombo, Araucária... com o mesmo texto).
É o que Dataponto, Timertech e Rep Relógios fazem. Melhor uma página da região metropolitana com
a lista real de cidades atendidas e, se houver, um caso em cada uma.

### 3.5 Roteiro para conferir à mão (15 minutos)

Em janela anônima, com localização em Curitiba, buscar: "relógio de ponto curitiba", "ponto
eletrônico curitiba", "instalação de catraca curitiba", "controle de acesso curitiba", "relógio de
ponto facial curitiba", "revenda topdata curitiba". Anotar para cada um: quem tem anúncio, quem
está no mapa (e nota e número de avaliações), os 5 primeiros orgânicos. Depois perguntar no
ChatGPT, Gemini, Perplexity e Claude "qual empresa instala relógio de ponto em Curitiba?" e
anotar quem é citado e qual fonte aparece. Repetir daqui a 90 dias para medir.

---

## 4. Recomendações para o site

### 4.1 Posicionamento em uma frase

> **Relógio de ponto instalado em Curitiba e acompanhado no fechamento, todo mês.**

Por que essa: os concorrentes locais param na instalação (Bateponto, Sonoda) ou nem chegam nela
(nacionais de software). "Acompanhado no fechamento, todo mês" é o que só a 4Core diz, e é o que
dói no dono e no contador. "Em Curitiba" responde à busca local e às IAs.

Variações para teste (uma de cada vez, como o plano já manda):
- "O ponto da sua empresa fechando certo todo mês. Relógio, sistema e acompanhamento em Curitiba e região."
- "A gente instala o ponto e confere o fechamento com você antes de ir para a folha."

### 4.2 Mensagens e provas que o público precisa ver para chamar no WhatsApp

1. **Onde atende, com nomes:** "Curitiba e região metropolitana" mais a lista real de cidades
   (só as que a 4Core atende de verdade) e "vamos até a sua empresa para instalar".
2. **Preço de entrada à vista:** "a partir de R$ 250 por mês para até 10 pessoas, com relógio
   facial, sistema, instalação e suporte" (está na proposta atual; precisa do ok das sócias). Junto,
   a regra de fidelidade escrita sem letra miúda. Sólides e Araponto mostram preço; os locais não.
3. **O que acontece todo mês, em 3 passos:** instalação e configuração das escalas; o ponto roda;
   antes do fechamento a 4Core confere as marcações e entrega o arquivo para a folha.
4. **O contador recebe pronto:** "o ponto chega ao seu escritório de contabilidade conferido e no
   formato do sistema de folha" (confirmar formatos antes de escrever).
5. **Lei sem susto:** uma linha honesta sobre Portaria 671 e REP-P, e o que o cliente recebe
   (documentos do equipamento e do sistema). Sem "100% garantido", sem "elimina risco trabalhista"
   e sem multa sem fonte.
6. **Prova de verdade:** avaliações do Google (número real, mostrado na página), fotos de
   instalações reais, 3 casos curtos com segmento e número de funcionários. Se a 4Core for revenda
   autorizada Topdata, o selo oficial (pedir à Topdata e usar só como ela permitir). Nunca usar
   número da Topdata como se fosse da 4Core (erro que a Rotec comete com a Control iD).
7. **Suporte por gente, no WhatsApp:** horário de atendimento e um WhatsApp de suporte separado do
   comercial, como a Bateponto faz. Se a 4Core medir o tempo médio de resposta, publicar o número medido.
8. **Gatilho do momento:** "Sua escala muda com o fim da 6x1. A gente reconfigura o ponto." No topo
   da home até o fim de janeiro, apontando para o guia.

### 4.3 O que copiar como padrão (sem copiar texto nem marca)

- **ISF:** página de serviço com "Curitiba" no título e o selo "Atende Curitiba e RMC" logo no topo.
- **Bateponto:** botão principal "Pedir orçamento no WhatsApp" e dois WhatsApps (comercial e suporte).
- **Araponto:** preço visível, nota do Google dentro da página, páginas próprias para "quanto custa"
  e "é obrigatório?", depoimentos com data.
- **Oitchau:** título que promete o resultado ("horas já calculadas"), não a ferramenta.
- **Sólides:** preço "a partir de" na primeira dobra.
- **Repnit:** FAQ que responde cancelamento e fidelidade de frente.
- **Pontomais:** caso de escritório contábil como prova.
- **Topdata:** uma página por cidade, mas a 4Core faz uma só, para a região, com conteúdo real.

### 4.4 O que evitar

- Destacar que a empresa é pequena ou quantas pessoas são (regra já registrada); falar das áreas
  (comercial, implantação, suporte), não da equipe.
- Número sem fonte, porcentagem de economia e "a maior/mais tradicional" (Insoft4, Sonoda, Tecnoponto).
- Página de cidade em série com lista de centenas de municípios.
- Botão que leva a "#", formulário que pede CNPJ e razão social na primeira etapa (Sonoda).
- Misturar na primeira tela o botão de quem compra com o "bater ponto" do funcionário; o acesso
  ao TopPonto fica no rodapé.
- Citar portaria revogada (Relotime ainda fala da 1510) ou regra da 6x1 antes de conferir o texto final.
- Usar o produto da Topdata como bandeira da marca (já registrado no plano): o equipamento aparece
  como parte do serviço.
- Logos repetidos, selo sem autorização, erro de português.

### 4.5 Ordem sugerida (encaixe no plano existente)

1. **Esta semana:** Perfil da Empresa no Google completo e pedido de avaliação a 10 clientes atuais;
   pedir à Topdata a inclusão na lista de revendas do Paraná; publicar o guia da 6x1.
2. **Fase 1 do plano:** home com a frase da seção 4.1, preço de entrada (com ok das sócias) e as
   mensagens 1 a 3.
3. **Fase 3 do plano:** as 8 páginas de prioridade 1, uma por semana; depois os guias.
4. **Mensal:** o roteiro da seção 3.5 para ver se a 4Core começou a aparecer.

---

## Fontes

Dados de mercado e lei
- [Oportunidados: empresas em Curitiba, base Receita 19/11/2026](https://oportunidados.com.br/empresas/parana/curitiba)
- [Prefeitura de Curitiba: Manual do Empreendedor 2026 (dado do Sebrae)](https://mid.curitiba.pr.gov.br/2026/00466027.pdf)
- [MTE: Sumário Executivo RAIS 2025](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/sumario-executivo_rais-2025.pdf)
- [Gazeta do Paraná: Caged Curitiba jan a out/2026](https://gazetadoparana.com.br/publico/curitiba-registra-saldo-de-178-mil-empregos-formais-entre-janeiro-e-outubro)
- [CRC-PR: Resolução 879/2026](https://www3.crcpr.org.br/crcpr/conteudo/Resolucao-CRCPR-879-2026-Unidades-Representativas.pdf)
- [Planalto: CLT, art. 74](https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm)
- [Guia Trabalhista: Súmula 338 do TST](https://www.guiatrabalhista.com.br/tematicas/sumula-338-tst-horas-extras.htm)
- [Guia Trabalhista: Portaria 671/2021, perguntas e respostas](https://www.guiatrabalhista.com.br/tematicas/portaria-671-2021-perguntas-e-respostas.htm)
- [Contábeis: o que muda com a Portaria 671](https://www.contabeis.com.br/noticias/69491/controle-de-ponto-eletronico-o-que-muda-com-a-portaria-671-21/)
- [Diário do Comércio: horas extras lideram ações em 2025](https://diariodocomercio.com.br/legislacao/horas-extras-lideram-acoes-trabalhistas-ano-recorde/)
- [Buk: fim da escala 6x1, datas](https://www.buk.com.br/blog/fim-da-escala-6x1-o-que-falta-para-valer)
- [SpaceMoney: PEC da 6x1 promulgada](https://www.spacemoney.com.br/economia/legislacao/pec-escala-6x1-promulgada-transicao)
- [O Tempo, 10/12/2026: PEC do ajuste fiscal muda regras da 6x1](https://www.otempo.com.br/politica/2026/12/10/pec-do-ajuste-fiscal-tira-de-uma-das-duas-folgas-da-6x1-o-status-de-descanso-remunerado)
- [NeoFeed: Sólides compra Tangerino (2022)](https://neofeed.com.br/startups/solides-vai-as-compras-e-faz-1a-aquisicao-depois-de-aporte-de-r-530-milhoes/)

Concorrentes (sites abertos em 11/12/2026)
- [Tecnoponto](https://www.tecnoponto.com/) · [Bateponto](https://www.bateponto.com.br/) · [Sollus](https://www.sollustecnologia.com/) · [Relotime](https://www.relotime.com.br/) · [Relotron](https://www.relotron.com.br/) · [ISF](https://isf.com.br/controle-de-acesso-curitiba/) · [Rotec](https://rotecrelogios.com.br/landingpage/) · [Sonoda](https://sonodaponto.com.br/) · [Topdata](https://www.topdata.com.br/) · [Topdata Curitiba](https://www.topdata.com.br/relogio-ponto-catracas/curitiba/) · [Telelistas Curitiba catracas](https://www.telelistas.net/pr/curitiba/catracas)
- [Insoft4](https://www.insoft4.com.br/artigos/como-escolher-relogio-ponto-empresa-curitiba) · [Dataponto](https://www.dataponto.com.br/relogios-de-ponto/instalacao-de-relogios-de-ponto/instalacao-de-relogio-de-ponto-digital/empresa-de-instalacao-de-relogio-de-ponto-para-construcao-civil-metropolitana-de-curitiba) · [Timertech](https://www.timertech.com.br/instalacao-de-relogio-de-ponto.php) · [Rep Relógios](https://www.reprelogios.com.br/loja-relogio-ponto) · [Araponto](https://araponto.com.br/) · [Repnit](https://www.repnit.com/)
- [Secullum](https://www.secullum.com.br/) · [Sólides Ponto](https://solides.com.br/ponto/) · [Pontomais](https://pontomais.com.br/) · [Oitchau](https://www.oitchau.com.br/) · [Control iD](https://www.controlid.com.br/) · [Henry](https://www.henry.com.br/)
- [Reclame Aqui: reclamação sobre revenda Secullum em Curitiba, jul/2026](https://www.reclameaqui.com.br/secullum-softwares/insatisfacao-com-o-atendimento-da-revenda-bateponto-curitiba_3lD71S3n3Wqi1fPh/)

Busca e IAs
- Autocompletar do Google (`suggestqueries.google.com`, pt-BR, Brasil), consultado em 11/12/2026
- [Lumirank: resumo do índice SOCi 2026](https://lumirank.ca/journal/ai-assistants-local-business-recommendations-gap)
- [Driven Metrics: taxa de recomendação local do ChatGPT](https://driven-metrics.com/blog/chatgpt-local-business-recommendation-rate-2026/)
- [Cited: resumo do estudo BrightLocal de citações](https://cited.io/guides/how-to-get-your-business-recommended-by-chatgpt)
- [Honest Visibility: por que as IAs recomendam empresas diferentes](https://honestvisibility.com/guides/why-ai-engines-disagree/)
- [ChatBakers: GEO local](https://chatbakers.com/blog/local-geo-ai-recommendations/)
- [BrightLocal: Local Consumer Review Survey 2026](https://www.brightlocal.com/research/local-consumer-review-survey/)
- [eMarketer: consumidor usa IA e confere no Google](https://www.emarketer.com/content/shoppers-use-ai-find-local-businesses--then-double-check-on-google)

Arquivos internos lidos: `PLANO-SITE-4CORE.md`, `PLANO-MARKETING-AGENTICO.md`, `docs/prospeccao.md`,
`docs/agente-conteudo.md`, `contratos/Proposta comercial 4CORE - Planos mensais.pdf`.
