import { Fragment, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Maximize2, Minimize2, Printer } from 'lucide-react';
import '@fontsource/poppins/300.css';
import '@fontsource/poppins/400.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import { api } from '../../services/api';
import { Card } from '../../shared/components/ui/Card';
import { CLIENT_FIELDS, money, type ClientInfo, type ProposalWithQuote, type Quote, type QuoteLine } from './documentos';

/**
 * Contrato no modelo "Contrato - ZOE PET SPA - Locacao REP-P": capa escura com o
 * relógio, faixa no topo de cada página, cláusulas numeradas em roxo e campos
 * pendentes marcados em amarelo. As cláusulas entram conforme o orçamento:
 * comodato (locação), venda, software e licença de catraca.
 */

interface Contratada {
  razao_social: string;
  cnpj: string;
  sede: string;
  representante: string;
  cargo: string;
  cpf: string;
}

interface Settings {
  vencimento: string;
  prazo_instalacao: string;
  cidade_assinatura: string;
  foro: string;
}

const CONTRATADA_KEY = '4core.contrato.contratada';
const EMPTY_CONTRATADA: Contratada = { razao_social: '', cnpj: '', sede: '', representante: '', cargo: '', cpf: '' };

const EXTENSO = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'onze', 'doze', 'treze', 'quatorze', 'quinze', 'dezesseis', 'dezessete', 'dezoito', 'dezenove', 'vinte'];
const qtd = (n: number) => `${n} (${EXTENSO[n] ?? n})`;

// nomes do equipamento no texto do contrato
const CONTRACT_NAMES: Record<string, string> = {
  leitora_facial: 'relógio de ponto eletrônico REP-P Facial 671, com reconhecimento facial, tela touch screen, comunicação Wi-Fi e leitor RFID',
  inner_rep_plus_lc_bio_prox: 'relógio de ponto eletrônico Inner Rep Plus LC Bio Prox',
  inner_rep_plus_prox: 'relógio de ponto eletrônico Inner Rep Plus Prox',
};
// valor de reposição (Cláusula de equipamento) = preço de venda direta da tabela, como no modelo (R$ 1.350,00 da leitora facial)
const REPLACEMENT: Record<string, number> = { leitora_facial: 1350, inner_rep_plus_lc_bio_prox: 1578.75, inner_rep_plus_prox: 1182.52 };

const equipKey = (line: QuoteLine) => line.id.replace(/^(cd|vd)_/, '');
const equipName = (line: QuoteLine) => CONTRACT_NAMES[equipKey(line)] ?? line.name.replace(' (comodato)', '');

function Pending({ value, label }: { value?: string; label: string }) {
  if (value && value.trim()) return <>{value}</>;
  return <mark className="ct-pending">[{label}]</mark>;
}

function ClauseTitle({ n, title }: { n: number; title: string }) {
  return (
    <div className="ct-clause">
      <div className="ct-clause-num">CLÁUSULA {n}</div>
      <h2>{title}</h2>
    </div>
  );
}

function buildDoc(proposal: ProposalWithQuote, quote: Quote, c: ClientInfo, k: Contratada, s: Settings) {
  const lines = quote.lines;
  const comodato = lines.filter((l) => l.category === 'comodato');
  const venda = lines.filter((l) => l.category === 'venda_direta' || l.id.startsWith('ac_catraca'));
  const software = lines.find((l) => l.category === 'software');
  const licenca = lines.find((l) => l.id === 'ac_topacesso_licenca');
  const servicos = lines.filter((l) => l.category === 'servicos');
  const t = quote.totals;
  const hasMonthly = t.monthly_final > 0;
  const months = t.comodato_months ?? 12;

  const docTitle = comodato.length ? 'Locação de Relógio de Ponto e Software' : venda.length ? 'Fornecimento de Equipamentos e Software' : 'Licença de Software de Ponto';
  const docKind = comodato.length ? 'CONTRATO DE LOCAÇÃO' : 'CONTRATO DE FORNECIMENTO';
  const resumo = [comodato.length || venda.some((l) => l.category === 'venda_direta') ? 'REP-P' : '', venda.some((l) => l.id.startsWith('ac_catraca')) ? 'CATRACA' : '', software ? 'TOPPONTO' : '', licenca ? 'TOPACESSO' : ''].filter(Boolean).join(' + ');
  const header = `${docKind} · ${resumo || 'CONTROLE DE PONTO'}`;
  const subtitle = [
    comodato.length ? comodato.map((l) => `${l.quantity} ${l.name.replace(' (comodato)', '').toLowerCase()}`).join(', ') + ' em locação' : '',
    venda.length ? venda.map((l) => `${l.quantity} ${l.name.toLowerCase()}`).join(', ') + ' em venda' : '',
    software ? 'software de gestão de ponto TopPonto' : '',
  ].filter(Boolean).join('; ') + ', com implantação e suporte.';

  const contratanteNome = c.razao_social || proposal.client;

  let clause = 0;
  const sections: ReactNode[] = [];

  // 1. Objeto
  clause += 1;
  const objeto: ReactNode[] = [];
  let sub = 0;
  if (comodato.length) {
    sub += 1;
    objeto.push(<p key="loc">{clause}.{sub}. A CONTRATADA loca à CONTRATANTE {comodato.map((l, i) => <Fragment key={l.id}>{i > 0 && (i === comodato.length - 1 ? ' e ' : '; ')}{qtd(l.quantity)} <strong>{equipName(l)}</strong></Fragment>)}, em conformidade com a Portaria MTE nº 671/2021.</p>);
  }
  if (venda.length) {
    sub += 1;
    objeto.push(<p key="venda">{clause}.{sub}. A CONTRATADA vende à CONTRATANTE {venda.map((l, i) => <Fragment key={l.id}>{i > 0 && (i === venda.length - 1 ? ' e ' : '; ')}{qtd(l.quantity)} <strong>{equipName(l)}</strong></Fragment>)}. A propriedade desses equipamentos passa à CONTRATANTE com a quitação do valor previsto na Cláusula 2.</p>);
  }
  if (software) {
    sub += 1;
    objeto.push(<p key="sw">{clause}.{sub}. A CONTRATADA concede à CONTRATANTE licença de uso, não exclusiva e intransferível, do software de gestão de ponto <strong>TopPonto</strong>, 100% online e em nuvem, com aplicativo para Android e iOS, durante a vigência deste contrato.</p>);
  }
  if (licenca) {
    sub += 1;
    objeto.push(<p key="lic">{clause}.{sub}. A CONTRATADA concede à CONTRATANTE {qtd(licenca.quantity)} licença(s) de uso do software de controle de acesso <strong>TopAcesso</strong>, cada uma para até 2 (dois) equipamentos, durante a vigência deste contrato.</p>);
  }
  if (servicos.length) {
    sub += 1;
    objeto.push(<p key="serv">{clause}.{sub}. A CONTRATADA presta à CONTRATANTE os serviços de {servicos.map((l) => `${l.name.toLowerCase()} (${qtd(l.quantity)})`).join(' e ')}.</p>);
  }
  if (comodato.length) {
    sub += 1;
    objeto.push(<p key="prop">{clause}.{sub}. Os equipamentos locados permanecem de propriedade da CONTRATADA durante toda a vigência e devem ser devolvidos ao fim do contrato, conforme a cláusula de equipamento e devolução.</p>);
  }
  sections.push(<section key="objeto"><ClauseTitle n={clause} title="Objeto" />{objeto}</section>);

  // 2. Valores
  clause += 1;
  const valoresClause = clause;
  sections.push(
    <section key="valores">
      <ClauseTitle n={clause} title="Valores contratados" />
      <p>{clause}.1. Os valores abaixo seguem a tabela de preços vigente da CONTRATADA ({quote.table_version}).</p>
      <table className="ct-table">
        <thead><tr><th>Item</th><th>Qtd.</th><th>Valor unitário</th><th>Total</th></tr></thead>
        <tbody>
          {lines.map((l) => (
            <tr key={l.id}>
              <td>{l.category === 'software' ? `Software TopPonto (${l.detail ?? ''})` : l.name}</td>
              <td>{l.quantity}</td>
              <td>{money(l.unit_price)}{l.billing === 'mensal' ? '/mês' : ''}</td>
              <td>{money(l.total)}{l.billing === 'mensal' ? '/mês' : ''}</td>
            </tr>
          ))}
          {t.discount_monthly > 0 && <tr className="ct-discount"><td colSpan={3}>Desconto de {String(quote.discount_percent).replace('.', ',')}% na mensalidade</td><td>− {money(t.discount_monthly)}/mês</td></tr>}
          {t.discount_one_time > 0 && <tr className="ct-discount"><td colSpan={3}>Desconto de {String(quote.discount_percent).replace('.', ',')}% no pagamento único</td><td>− {money(t.discount_one_time)}</td></tr>}
        </tbody>
      </table>
      <div className="ct-plans">
        {hasMonthly && (
          <div className="ct-plan">
            <div className="ct-plan-kicker">MENSALIDADE</div>
            <div className="ct-plan-title">{software && quote.employees ? `Até ${software.name.match(/a ([\d.]+) func/)?.[1] ?? quote.employees} colaboradores` : 'Valor mensal'}</div>
            <div className="ct-plan-value">{money(t.monthly_final).replace(/,(\d\d)$/, '')}<small>,{money(t.monthly_final).slice(-2)}/mês</small></div>
            <div className="ct-plan-note">{comodato.length ? `Prazo mínimo de ${months} meses` : 'Cobrança mensal recorrente'}</div>
          </div>
        )}
        {t.one_time_final > 0 && (
          <div className="ct-plan">
            <div className="ct-plan-kicker">PAGAMENTO ÚNICO</div>
            <div className="ct-plan-title">Equipamentos e serviços</div>
            <div className="ct-plan-value">{money(t.one_time_final).replace(/,(\d\d)$/, '')}<small>,{money(t.one_time_final).slice(-2)}</small></div>
            <div className="ct-plan-note">{quote.payment_terms || 'Forma de pagamento conforme Cláusula de pagamento'}</div>
          </div>
        )}
      </div>
      {software && <p>{clause}.2. Se o número de colaboradores ativos passar do limite da faixa contratada, a mensalidade do software passa para a faixa seguinte da tabela vigente a partir do mês seguinte, sem reiniciar o prazo mínimo.</p>}
    </section>,
  );

  // 3. O que está incluso (mensalidade)
  if (comodato.length || software) {
    clause += 1;
    sections.push(
      <section key="incluso">
        <ClauseTitle n={clause} title="O que está incluso" />
        <p>{clause}.1. Estão inclusos na mensalidade:</p>
        <ul>
          {comodato.length > 0 && <li>instalação e configuração do equipamento no endereço da CONTRATANTE;</li>}
          {software && <li>implantação do sistema, com parametrização de jornadas, escalas e regras da empresa;</li>}
          {software && <li>licença de uso do software administrativo TopPonto;</li>}
          {software && <li>registro de entrada, saída e intervalos;</li>}
          {software && <li>relatórios de frequência, atrasos, faltas, horas extras e banco de horas;</li>}
          {software && <li>cadastro e gerenciamento dos colaboradores;</li>}
          {software && <li>acesso remoto pelo computador e pelo celular (Android e iOS);</li>}
          <li>suporte técnico{comodato.length ? ' e manutenção do equipamento' : ''}, em horário comercial, por chat e WhatsApp;</li>
          {software && <li>armazenamento dos registros em nuvem.</li>}
        </ul>
        <p>{clause}.2. A instalação e o início de funcionamento do sistema ocorrerão em até <Pending value={s.prazo_instalacao} label="10" /> dias úteis após a assinatura deste contrato e o envio, pela CONTRATANTE, dos dados dos colaboradores.</p>
        {comodato.length > 0 && <p>{clause}.3. A manutenção inclui o reparo ou a substituição do equipamento locado em caso de defeito de funcionamento, sem custo para a CONTRATANTE, exceto nos casos de perda, furto, roubo ou mau uso.</p>}
      </section>,
    );
  }

  // 4. Pagamento e reajuste
  clause += 1;
  let p = 0;
  const pagamento: ReactNode[] = [];
  if (hasMonthly) {
    p += 1;
    pagamento.push(<p key="m">{clause}.{p}. A mensalidade de {money(t.monthly_final)} será paga por boleto bancário ou cartão de crédito recorrente, com vencimento todo dia <Pending value={s.vencimento} label="10" /> de cada mês. A primeira mensalidade vence no mês seguinte à instalação.</p>);
  }
  if (t.one_time_final > 0) {
    p += 1;
    pagamento.push(<p key="u">{clause}.{p}. O pagamento único de {money(t.one_time_final)}, referente aos equipamentos vendidos e serviços da Cláusula {valoresClause}, será feito da seguinte forma: <Pending value={quote.payment_terms ?? ''} label="forma de pagamento" />.</p>);
  }
  p += 1;
  pagamento.push(<p key="atraso">{clause}.{p}. Em caso de atraso, incidem multa de 2% (dois por cento) e juros de 1% (um por cento) ao mês, calculados pro rata die, sobre o valor em aberto.</p>);
  if (hasMonthly) {
    p += 1;
    pagamento.push(<p key="susp">{clause}.{p}. Após 30 (trinta) dias de atraso, a CONTRATADA poderá suspender o acesso ao software, mediante aviso prévio de 5 (cinco) dias. Os registros de ponto continuam guardados e o acesso volta após a quitação.</p>);
    p += 1;
    pagamento.push(<p key="reaj">{clause}.{p}. A mensalidade será reajustada a cada 12 (doze) meses pela variação acumulada do IPCA/IBGE no período.</p>);
  }
  sections.push(<section key="pagamento"><ClauseTitle n={clause} title="Pagamento e reajuste" />{pagamento}</section>);

  // 5. Prazo
  if (hasMonthly) {
    clause += 1;
    const exemplo = t.monthly_final * 6 * 0.5;
    sections.push(
      <section key="prazo">
        <ClauseTitle n={clause} title="Prazo, renovação e rescisão" />
        <p>{clause}.1. Este contrato tem prazo mínimo de {months} ({EXTENSO[months] ?? months}) meses, contados da data de instalação{comodato.length ? ' do equipamento' : ''}.</p>
        <p>{clause}.2. Encerrado o prazo mínimo, o contrato se renova automaticamente por prazo indeterminado, nas mesmas condições, podendo qualquer parte encerrá-lo sem multa, com aviso prévio por escrito de 30 (trinta) dias.</p>
        <p>{clause}.3. Se a CONTRATANTE rescindir o contrato antes de completar {months} ({EXTENSO[months] ?? months}) meses, pagará multa equivalente a 50% (cinquenta por cento) das mensalidades restantes até o fim do prazo mínimo.</p>
        <div className="ct-note"><strong>Exemplo:</strong> com mensalidade de {money(t.monthly_final)}, a rescisão no 6º mês deixa 6 mensalidades restantes; a multa é de 6 × {money(t.monthly_final)} × 50% = {money(exemplo)}.</div>
        <p>{clause}.4. Não há multa quando a rescisão decorrer de descumprimento deste contrato pela CONTRATADA, como falta de suporte ou equipamento sem funcionar por mais de 10 (dez) dias úteis após a reclamação.</p>
      </section>,
    );
  }

  // 6. Obrigações
  clause += 1;
  sections.push(
    <section key="obrig">
      <ClauseTitle n={clause} title="Obrigações das partes" />
      <p>{clause}.1. Cabe à CONTRATADA: entregar{comodato.length ? ', instalar e manter o equipamento funcionando' : ' os equipamentos'}; {software ? 'manter o software disponível; ' : ''}prestar suporte em horário comercial; e guardar os registros de ponto conforme a Portaria MTE nº 671/2021.</p>
      <p>{clause}.2. Cabe à CONTRATANTE: pagar os valores em dia; fornecer ponto de energia e rede Wi-Fi no local de instalação; informar os dados dos colaboradores; e usar os equipamentos conforme as orientações da CONTRATADA.</p>
    </section>,
  );

  // 7. Equipamento e devolução (locação)
  if (comodato.length) {
    clause += 1;
    sections.push(
      <section key="equip">
        <ClauseTitle n={clause} title="Equipamento e devolução" />
        <p>{clause}.1. A CONTRATANTE é fiel depositária dos equipamentos locados e não pode vendê-los, emprestá-los ou retirá-los do endereço de instalação sem autorização por escrito da CONTRATADA.</p>
        <p>{clause}.2. Ao fim do contrato, os equipamentos serão devolvidos em até 10 (dez) dias, em bom estado, ressalvado o desgaste natural do uso. A CONTRATADA poderá retirá-los no local.</p>
        <p>{clause}.3. Em caso de perda, furto, roubo ou dano por mau uso, a CONTRATANTE pagará o valor de reposição do equipamento, fixado em {comodato.map((l, i) => <Fragment key={l.id}>{i > 0 && '; '}{money(REPLACEMENT[equipKey(l)] ?? l.unit_price * months)} por {l.name.replace(' (comodato)', '').toLowerCase()}</Fragment>)}, ou o custo do reparo, se menor.</p>
      </section>,
    );
  }

  // 8. LGPD
  clause += 1;
  sections.push(
    <section key="lgpd">
      <ClauseTitle n={clause} title="Proteção de dados (LGPD)" />
      <p>{clause}.1. A CONTRATANTE é a controladora dos dados dos colaboradores, inclusive a imagem facial, e a CONTRATADA atua como operadora, tratando esses dados apenas para o controle de jornada{licenca ? ' e de acesso' : ''}, nos termos da Lei nº 13.709/2018.</p>
      <p>{clause}.2. Ao fim do contrato, a CONTRATADA disponibilizará os registros de ponto em arquivo (AFD e relatórios) e eliminará os dados biométricos em até 30 (trinta) dias, salvo obrigação legal de guarda.</p>
    </section>,
  );

  // 9. Foro
  clause += 1;
  sections.push(
    <section key="foro">
      <ClauseTitle n={clause} title="Foro" />
      <p>{clause}.1. Fica eleito o foro da comarca de <Pending value={s.foro} label="Natal/RN" /> para resolver questões deste contrato.</p>
      <p className="ct-closing">E, por estarem de acordo, as partes assinam este contrato em 2 (duas) vias de igual teor, ou eletronicamente.</p>
      <p><Pending value={s.cidade_assinatura} label="Cidade" />, ____ de ______________ de {new Date().getFullYear()}.</p>
      <div className="ct-signatures">
        <div><strong>CONTRATADA</strong><br />4CORE <Pending value={k.razao_social} label="razão social" /><br />CNPJ <Pending value={k.cnpj} label="CNPJ da 4Core" /></div>
        <div><strong>CONTRATANTE</strong><br />{contratanteNome.toUpperCase()}<br />CNPJ <Pending value={c.cnpj} label="CNPJ" /></div>
        <div><strong>Testemunha 1</strong><br />Nome:<br />CPF:</div>
        <div><strong>Testemunha 2</strong><br />Nome:<br />CPF:</div>
      </div>
    </section>,
  );

  return { docTitle, header, subtitle, contratanteNome, sections };
}

function ContractDocument({ proposal, quote, client, contratada, settings }: { proposal: ProposalWithQuote; quote: Quote; client: ClientInfo; contratada: Contratada; settings: Settings }) {
  const doc = buildDoc(proposal, quote, client, contratada, settings);
  return (
    <div className="ct-doc">
      <div className="ct-cover">
        <img className="ct-cover-logo" src="/documentos/logo-4core.png" alt="4Core" />
        <img className="ct-cover-device" src="/documentos/relogio-rep-p.png" alt="" />
        <div className="ct-cover-text">
          <div className="ct-kicker">C O N T R A T O</div>
          <h1>{doc.docTitle}</h1>
          <p>{doc.subtitle.charAt(0).toUpperCase() + doc.subtitle.slice(1)}</p>
        </div>
        <div className="ct-cover-parties">
          <div><span>Contratante</span><strong>{doc.contratanteNome.toUpperCase()}</strong>{client.cnpj && <em>CNPJ {client.cnpj}</em>}</div>
          <div className="right"><span>Contratada</span><strong>4Core</strong><em>Natal/RN · {new Date().getFullYear()}</em></div>
        </div>
      </div>

      <table className="ct-body">
        <thead><tr><td><div className="ct-band"><img src="/documentos/logo-4core.png" alt="4Core" /><span>{doc.header}</span></div></td></tr></thead>
        <tfoot><tr><td><div className="ct-footer"><span>4Core · Controle de jornada com clareza, consistência e segurança</span><span>Rubricas: ______ ______</span></div></td></tr></tfoot>
        <tbody><tr><td>
          <div className="ct-content">
            <section>
              <div className="ct-clause"><div className="ct-clause-num">PARTES</div><h2>Identificação das partes</h2></div>
              <div className="ct-parties">
                <div>
                  <div className="ct-party-kicker">CONTRATADA</div>
                  <strong>4CORE <Pending value={contratada.razao_social} label="razão social" /></strong>
                  <p>CNPJ <Pending value={contratada.cnpj} label="CNPJ da 4Core" /><br />Sede: <Pending value={contratada.sede} label="endereço completo" /><br />Representante: <Pending value={contratada.representante} label="nome" />, <Pending value={contratada.cargo} label="cargo" />, CPF <Pending value={contratada.cpf} label="CPF" /></p>
                </div>
                <div>
                  <div className="ct-party-kicker">CONTRATANTE</div>
                  <strong>{doc.contratanteNome.toUpperCase()}</strong>
                  <p>
                    {client.nome_fantasia && <>Nome fantasia: {client.nome_fantasia} · </>}CNPJ <Pending value={client.cnpj} label="CNPJ" /><br />
                    <Pending value={[client.endereco, client.cidade_uf].filter(Boolean).join(', ')} label="endereço completo" /><br />
                    Representante: <Pending value={client.representante} label="nome" />, <Pending value={client.cargo} label="cargo" />, CPF <Pending value={client.cpf_representante} label="CPF" />
                  </p>
                </div>
              </div>
              <p>As partes acima firmam o presente contrato, regido pelas cláusulas a seguir.</p>
            </section>
            {doc.sections}
          </div>
        </td></tr></tbody>
      </table>
    </div>
  );
}

const CONTRACT_CSS = `
.ct-doc { font-family: 'Poppins', system-ui, sans-serif; color: #1b1530; font-size: 10.5pt; line-height: 1.6; }
.ct-doc * { box-sizing: border-box; }
.ct-cover { position: relative; width: 210mm; height: 297mm; background: #07040f url(/documentos/contrato-capa.jpg) center/cover; color: #fff; overflow: hidden; break-after: page; page-break-after: always; }
.ct-cover-logo { position: absolute; left: 14mm; top: 16mm; width: 70mm; }
.ct-cover-device { position: absolute; right: 9mm; top: 70mm; width: 82mm; }
.ct-cover-text { position: absolute; left: 20mm; top: 92mm; width: 100mm; }
.ct-kicker { font-size: 9pt; letter-spacing: .3em; color: #c9b8f2; }
.ct-cover h1 { font-size: 31pt; line-height: 1.12; font-weight: 700; margin: 6mm 0 6mm; }
.ct-cover-text p { font-weight: 300; font-size: 11pt; color: #e6def8; }
.ct-cover-parties { position: absolute; left: 20mm; right: 20mm; bottom: 24mm; border-top: 1px solid rgba(201,184,242,.5); padding-top: 7mm; display: flex; justify-content: space-between; font-size: 10pt; }
.ct-cover-parties div { display: flex; flex-direction: column; gap: 1mm; }
.ct-cover-parties .right { text-align: right; }
.ct-cover-parties span { color: #d6cbf3; font-weight: 300; }
.ct-cover-parties em { font-style: normal; color: #d6cbf3; font-weight: 300; }
.ct-body { width: 210mm; border-collapse: collapse; }
.ct-body > thead td, .ct-body > tfoot td, .ct-body > tbody td { padding: 0; }
.ct-band { height: 20mm; background: #0b0617 url(/documentos/contrato-faixa.jpg) center/cover; display: flex; align-items: center; justify-content: space-between; padding: 0 14mm; }
.ct-band img { height: 7mm; }
.ct-band span { color: #e6def8; font-size: 6.5pt; letter-spacing: .25em; }
.ct-footer { display: flex; justify-content: space-between; padding: 4mm 20mm 6mm; font-size: 6.5pt; color: #4a4360; }
.ct-content { padding: 8mm 20mm 4mm; }
.ct-content section { margin-bottom: 6mm; }
.ct-content p { margin: 0 0 3mm; text-align: justify; }
.ct-clause { border-left: 3px solid #8b5cf6; padding-left: 4mm; margin: 2mm 0 4mm; break-after: avoid; page-break-after: avoid; }
.ct-clause-num { font-size: 8pt; letter-spacing: .2em; color: #8a7fa6; }
.ct-clause h2 { font-size: 13pt; font-weight: 600; color: #7c3aed; margin: 0; }
.ct-parties { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-bottom: 4mm; }
.ct-parties > div { background: #f3effc; border-radius: 4mm; padding: 5mm; font-size: 9.5pt; }
.ct-parties p { text-align: left; margin: 1mm 0 0; }
.ct-party-kicker { font-size: 7.5pt; letter-spacing: .2em; color: #7c3aed; font-weight: 600; margin-bottom: 1mm; }
.ct-content ul { margin: 0 0 3mm; padding-left: 5mm; }
.ct-content li::marker { color: #8b5cf6; }
.ct-table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm; font-size: 9pt; }
.ct-table th { text-align: left; font-weight: 600; color: #7c3aed; border-bottom: 1px solid #d9cff3; padding: 1.5mm 2mm; }
.ct-table td { border-bottom: 1px solid #eee8fa; padding: 1.5mm 2mm; }
.ct-table td:nth-child(n+2), .ct-table th:nth-child(n+2) { text-align: right; white-space: nowrap; }
.ct-discount td { color: #047857; }
.ct-plans { display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 5mm; margin: 2mm 0 4mm; break-inside: avoid; page-break-inside: avoid; }
.ct-plan { border-radius: 4mm; padding: 5mm 6mm; color: #fff; background: #0b0617 url(/documentos/contrato-capa.jpg) center/cover; }
.ct-plan-kicker { font-size: 8pt; letter-spacing: .25em; color: #d6cbf3; }
.ct-plan-title { font-weight: 600; font-size: 12.5pt; margin-top: 1mm; }
.ct-plan-value { font-weight: 700; font-size: 24pt; line-height: 1.2; }
.ct-plan-value small { font-size: 10pt; font-weight: 300; }
.ct-plan-note { font-size: 8.5pt; font-weight: 300; color: #e6def8; }
.ct-note { background: #f3effc; border-radius: 3mm; padding: 3mm 5mm; font-size: 9pt; margin: 0 0 3mm; }
.ct-pending { background: #fdf0b5; color: #1b1530; padding: 0 1mm; border-radius: 1mm; }
.ct-closing { margin-top: 6mm !important; }
.ct-signatures { display: grid; grid-template-columns: 1fr 1fr; gap: 12mm 12mm; margin-top: 14mm; font-size: 9pt; break-inside: avoid; page-break-inside: avoid; }
.ct-signatures > div { border-top: 1.5px solid #1b1530; padding-top: 2mm; }
.ct-print-root { display: none; }
@media print {
  @page { size: A4; margin: 0; }
  html, body { background: #fff !important; }
  body > *:not(.ct-print-root) { display: none !important; }
  .ct-print-root { display: block !important; }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
}
`;

/** Largura da folha A4 em px CSS (210 mm a 96 dpi). */
const SHEET_PX = 794;

/** A previa do contrato e uma folha A4 de 794 px. No celular ela rolava de
 *  lado; aqui ela encolhe para caber na largura, com um botao para ver em
 *  tamanho real. `zoom` (e nao `transform`) porque reduz tambem o espaco que a
 *  folha ocupa no layout. */
function SheetPreview({ children }: { children: ReactNode }) {
  const boxRef = useRef<HTMLDivElement>(null);
  const [available, setAvailable] = useState(SHEET_PX);
  const [realSize, setRealSize] = useState(false);

  useEffect(() => {
    const node = boxRef.current;
    if (!node || typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(([entry]) => setAvailable(entry.contentRect.width));
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  const scale = Math.min(1, available / SHEET_PX);
  const shrinks = scale < 0.98;

  return (
    <div className="min-w-0 rounded-2xl p-3 sm:p-4" style={{ background: 'var(--erp-surface-3)' }}>
      {shrinks && (
        <div className="mb-2 flex items-center justify-between gap-3">
          <p className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>{realSize ? 'Tamanho real: arraste para os lados.' : 'Prévia reduzida. O PDF sai em A4.'}</p>
          <button type="button" onClick={() => setRealSize((value) => !value)} className="flex min-h-11 shrink-0 items-center gap-1.5 rounded-xl px-3 text-xs font-medium" style={{ background: 'var(--erp-surface)', color: 'var(--erp-text)', border: '1px solid var(--erp-border)' }}>
            {realSize ? <Minimize2 size={14} /> : <Maximize2 size={14} />}{realSize ? 'Caber na tela' : 'Tamanho real'}
          </button>
        </div>
      )}
      <div ref={boxRef} className={realSize ? 'overflow-x-auto' : 'overflow-hidden'}>
        <div className="mx-auto w-[210mm] bg-white shadow-xl" style={!realSize && shrinks ? { zoom: scale } : undefined}>
          {children}
        </div>
      </div>
    </div>
  );
}

export default function ContratoPage() {
  const { id } = useParams();
  const [proposal, setProposal] = useState<ProposalWithQuote | null>(null);
  const [error, setError] = useState('');
  const [client, setClient] = useState<ClientInfo>({});
  const [contratada, setContratada] = useState<Contratada>(() => {
    try { return { ...EMPTY_CONTRATADA, ...JSON.parse(localStorage.getItem(CONTRATADA_KEY) || '{}') }; } catch { return EMPTY_CONTRATADA; }
  });
  const [chosen, setChosen] = useState(0);
  const [settings, setSettings] = useState<Settings>({ vencimento: '10', prazo_instalacao: '10', cidade_assinatura: 'Natal/RN', foro: 'Natal/RN' });

  useEffect(() => {
    api.get(`/proposals/${id}`)
      .then(({ data }) => { setProposal(data); setClient(data.quote?.client_info ?? {}); })
      .catch(() => setError('Proposta não encontrada.'));
  }, [id]);

  useEffect(() => { localStorage.setItem(CONTRATADA_KEY, JSON.stringify(contratada)); }, [contratada]);

  const fullQuote = proposal?.quote;
  const hasOptions = (fullQuote?.options?.length ?? 0) > 1;
  // com opções, o contrato sai da opção que o cliente escolheu
  const quote: Quote | null | undefined = fullQuote && hasOptions ? { ...fullQuote, ...fullQuote.options![Math.min(chosen, fullQuote.options!.length - 1)] } : fullQuote;
  const pendingCount = useMemo(() => {
    const required = [client.razao_social || proposal?.client, client.cnpj, client.endereco, client.representante, client.cargo, client.cpf_representante, contratada.razao_social, contratada.cnpj, contratada.sede, contratada.representante, contratada.cargo, contratada.cpf];
    return required.filter((v) => !v || !String(v).trim()).length;
  }, [client, contratada, proposal]);

  async function saveClientInfo() {
    if (!proposal?.quote?.input) return;
    const { data } = await api.patch(`/proposals/${proposal.id}`, { quote: { ...proposal.quote.input, client_info: client } });
    setProposal(data);
  }

  if (error) return <Card padding="lg"><p className="text-sm" style={{ color: 'var(--erp-rose)' }}>{error}</p></Card>;
  if (!proposal) return <div className="h-40 animate-pulse rounded-2xl" style={{ background: 'var(--erp-surface-2)' }} />;
  if (!quote || quote.lines.length === 0) {
    return <Card padding="lg"><p className="text-sm" style={{ color: 'var(--erp-text-muted)' }}>Essa proposta foi cadastrada sem a calculadora. <Link to={`/comercial/orcamento?proposta=${proposal.id}`} className="underline">Monte o orçamento</Link> para gerar o contrato.</p></Card>;
  }

  const inputStyle = { background: 'var(--erp-surface-2)', border: '1px solid var(--erp-border)', color: 'var(--erp-text)' };
  const field = (label: string, value: string, onChange: (v: string) => void, wide = false) => (
    <label key={label} className={`text-xs ${wide ? 'sm:col-span-2' : ''}`} style={{ color: 'var(--erp-text-muted)' }}>{label}
      <input value={value} onChange={(e) => onChange(e.target.value.slice(0, 200))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
    </label>
  );

  const docProps = { proposal, quote, client, contratada, settings };

  return (
    <div className="space-y-5">
      <style>{CONTRACT_CSS}</style>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <Link to="/comercial/propostas" className="mb-1 flex items-center gap-1 text-xs" style={{ color: 'var(--erp-text-muted)' }}><ArrowLeft size={12} /> Propostas</Link>
          <h1 className="text-2xl font-bold" style={{ color: 'var(--erp-text)' }}>Contrato · {proposal.client}</h1>
          <p className="text-sm" style={{ color: pendingCount ? 'var(--erp-amber)' : 'var(--erp-emerald)' }}>{pendingCount ? `${pendingCount} campo(s) pendente(s), marcados em amarelo no documento.` : 'Todos os campos preenchidos.'}</p>
        </div>
        <button type="button" onClick={() => { void saveClientInfo(); window.print(); }} className="flex items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-medium" style={{ background: 'var(--erp-violet)', color: '#fff' }}>
          <Printer size={14} /> Imprimir / salvar PDF
        </button>
      </div>

      <div className="grid gap-5 xl:grid-cols-[380px_minmax(0,1fr)]">
        <div className="space-y-4">
          <Card padding="lg">
            <h2 className="mb-3 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Contratante</h2>
            <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-1">
              {CLIENT_FIELDS.filter((f) => !['email', 'telefone'].includes(f.key)).map((f) => field(f.label, client[f.key] ?? '', (v) => setClient((prev) => ({ ...prev, [f.key]: v })), f.key === 'endereco'))}
            </div>
            <button type="button" onClick={() => void saveClientInfo()} className="mt-3 text-xs font-medium underline" style={{ color: 'var(--erp-violet-light)' }}>Guardar dados do cliente na proposta</button>
          </Card>
          <Card padding="lg">
            <h2 className="mb-1 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Contratada (4Core)</h2>
            <p className="mb-3 text-xs" style={{ color: 'var(--erp-text-muted)' }}>Fica guardado neste navegador para os próximos contratos.</p>
            <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-1">
              {field('Razão social', contratada.razao_social, (v) => setContratada((p) => ({ ...p, razao_social: v })))}
              {field('CNPJ', contratada.cnpj, (v) => setContratada((p) => ({ ...p, cnpj: v })))}
              {field('Sede (endereço completo)', contratada.sede, (v) => setContratada((p) => ({ ...p, sede: v })), true)}
              {field('Representante', contratada.representante, (v) => setContratada((p) => ({ ...p, representante: v })))}
              {field('Cargo', contratada.cargo, (v) => setContratada((p) => ({ ...p, cargo: v })))}
              {field('CPF do representante', contratada.cpf, (v) => setContratada((p) => ({ ...p, cpf: v })))}
            </div>
          </Card>
          <Card padding="lg">
            <h2 className="mb-3 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Condições</h2>
            {hasOptions && (
              <label className="mb-2 block text-xs" style={{ color: 'var(--erp-text-muted)' }}>Opção escolhida pelo cliente
                <select value={chosen} onChange={(e) => setChosen(Number(e.target.value))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle}>
                  {fullQuote!.options!.map((o, i) => <option key={i} value={i}>{o.label} · {o.totals.monthly_final ? `${money(o.totals.monthly_final)}/mês` : ''}{o.totals.one_time_final ? ` + ${money(o.totals.one_time_final)}` : ''}</option>)}
                </select>
              </label>
            )}
            <div className="grid grid-cols-2 gap-2">
              {field('Dia de vencimento', settings.vencimento, (v) => setSettings((p) => ({ ...p, vencimento: v.replace(/\D/g, '').slice(0, 2) })))}
              {field('Prazo de instalação (dias úteis)', settings.prazo_instalacao, (v) => setSettings((p) => ({ ...p, prazo_instalacao: v.replace(/\D/g, '').slice(0, 3) })))}
              {field('Cidade da assinatura', settings.cidade_assinatura, (v) => setSettings((p) => ({ ...p, cidade_assinatura: v })))}
              {field('Foro', settings.foro, (v) => setSettings((p) => ({ ...p, foro: v })))}
            </div>
          </Card>
        </div>

        <SheetPreview>
          <ContractDocument {...docProps} />
        </SheetPreview>
      </div>

      {createPortal(<div className="ct-print-root"><ContractDocument {...docProps} /></div>, document.body)}
    </div>
  );
}
