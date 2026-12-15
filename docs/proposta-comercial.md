# Proposta comercial em PDF

Gerada por `backend/app/services/proposal_pdf.py` (páginas) e `proposal_pdf_kit.py` (fontes, cores,
ícones, QR), na rota `GET /proposals/{id}/pdf`. Substituiu, em 15/12/2026, o deck de 7 slides 16:9
(`Proposta comercial 4CORE - Planos mensais.pdf`), que só tinha o slide de preço trocado.

## Formato e ordem

A4 retrato, texto vetorial com Poppins, cerca de 0,8 MB, 5 páginas:

1. **Capa**: "Proposta para {cliente}", promessa de resultado, nº de funcionários, quem recebe,
   emissão e validade, foto real do produto.
2. **Investimento**: opções lado a lado com a recomendada em destaque, o que cada uma inclui, totais
   em 12, 24 e 36 meses, e a frase de comodato x compra (mês em que a compra passa a compensar).
   Com uma opção só, um cartão com itens à esquerda e preço à direita.
3. **O que você recebe**: blocos só do que está na proposta (leitor, software, app, acesso), com
   fotos reais do site.
4. **Como começa**: 4 passos com implantação guiada pelo WhatsApp, mais as perguntas frequentes.
5. **Próximo passo**: aprovar pelo WhatsApp (botão e QR com o nº da proposta), aceite por escrito
   e pedido para encaminhar ao sócio ou ao contador.

## Por que assim (pesquisa de 15/12/2026)

Os números são de fornecedores de software de proposta, a partir da base dos próprios clientes.
Mostram correlação, não causa.

- **Tamanho:** propostas ganhas têm 7 seções e 11 páginas; as perdidas, 13
  ([Proposify 2026](https://www.proposify.com/state-of-proposals-2026)).
- **Preço cedo:** introdução e preço somam 67% do tempo de leitura
  ([Better Proposals 2022](https://betterproposals.io/reports/2022/)). "Investimento" é o nome mais
  comum da seção nas propostas assinadas ([BP 2018](https://betterproposals.io/report/2018/)).
- **Opções e recomendada:** o setor usa 3 planos com o do meio destacado (selo "Mais escolhido" da
  [Pontotel](https://www.pontotel.com.br/planos/)). Os dados de proposta não isolam o efeito das 3
  opções: a base é o efeito chamariz (Huber et al., 1981).
- **Celular:** 58% das propostas são abertas primeiro no celular (BP 2022), por isso o retrato.
- **Personalização:** com 30% do resumo personalizado, o fechamento sobe 50% (Proposify 2024).
- **Imagens:** 83% das ganhas têm imagens (Proposify 2026).
- **Mais de um leitor:** +20% de fechamento quando mais de uma pessoa vê a proposta (Proposify 2026).
- **Assinatura eletrônica:** +15% de fechamento, e +65% quando a proposta já vai assinada pelo
  vendedor (Proposify 2026). Ainda não temos; hoje o aceite é pelo WhatsApp.
- **Comodato x compra:** o mercado vende o comodato por caixa zero e conveniência, não por ser mais
  barato, e mostra a conta ([FoxPonto](https://www.foxponto.com.br/),
  [IDStore](https://www.idstore.com.br/locacao-relogio-de-ponto)).
- **Perguntas frequentes:** as respostas citam só fonte oficial:
  - REP-P sem homologação, com registro no INPI:
    [Perguntas e Respostas do MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/fiscalizacao-do-trabalho/Perguntas%20e%20Respostas%20REP).
  - Biometria para cumprir obrigação legal: LGPD, art. 11, II, "a".

## Regras de conteúdo

- Sem visita técnica: a implantação é guiada pelo WhatsApp.
- Nada de "somos quatro" ou de tamanho da equipe, e nunca Fortini.
- Nenhum número de terceiro apresentado como se fosse da 4Core.
- Custo e margem (`quote["internal"]`) nunca entram no PDF; há teste para isso.
- "E se a internet cair?" fica fora até a Topdata confirmar que o leitor e o TopPonto guardam a
  marcação sem internet.
- Fidelidade (confirmado pela Andressa em 15/12/2026): o comodato tem mínimo de 12 meses e o plano só
  com o app não tem fidelidade. Para a opção com compra de equipamento a regra não foi definida, e a
  célula fica em branco.

## Logo do cliente

É opcional e fica no campo "Logo do cliente" da calculadora, gravado em `proposals.client_logo`.

- **Tratamento:** o backend (`app/services/client_logo.py`) aceita PNG, JPG ou WEBP de até 3 MB.
  Abre o arquivo com o Pillow, corta a margem branca ou transparente, reduz para 720×320 e regrava em
  PNG, o que descarta metadados.
- **No PDF:** sai num cartão branco na capa, porque logo escuro some no roxo, e pequeno no cabeçalho
  das páginas.
- **Listagem:** a lista de propostas não carrega o logo, só `has_logo`.

## Confirmado em 15/12/2026

- O certificado do TopPonto no INPI está ok; a resposta sobre REP-P nas perguntas frequentes vale.
- A capa usa "Comercial 4Core" com o WhatsApp (41) 98847-6431.

## Ideias para depois

- Vídeo curto de 1 minuto ou depoimento real de cliente. Não há nenhum inventado no PDF.
- Assinatura eletrônica no lugar do aceite pelo WhatsApp.
