import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { AlertTriangle, Calculator, CheckCircle2, ChevronDown, Copy, Download, ImagePlus, Star, Eye, EyeOff, FileSignature, Minus, Plus, RotateCcw, Save, Search, Send, Sparkles, Users } from 'lucide-react';
import { api } from '../../services/api';
import { Card } from '../../shared/components/ui/Card';
import { deviceSharesFiles } from '../../shared/fileDelivery';
import { CLIENT_FIELDS, downloadProposalPdf, money, shareProposalPdf, type Billing, type ClientInfo, type DiscountTarget, type ProposalWithQuote, type Quote } from './documentos';

interface PriceItem {
  id: string;
  category: string;
  name: string;
  price: number;
  cost: number;
  billing: Billing;
  payoff?: number;
}

interface SoftwareTier {
  min: number;
  max: number;
  price: number;
  label: string;
  price_per_employee: number;
}

interface PriceTable {
  version: string;
  comodato_months: number;
  categories: Record<string, string>;
  items: PriceItem[];
  software_tiers: SoftwareTier[];
}

interface LeadOption {
  id: string;
  name: string;
  company?: string | null;
  email?: string | null;
  stage?: string | null;
}

const pct = (value: number | null) => (value === null ? '—' : `${value.toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`);

const SECTION_ORDER = ['venda_direta', 'comodato', 'acesso', 'servicos'];
const SECTION_HINT: Record<string, string> = {
  venda_direta: 'Equipamento vendido, pagamento único.',
  comodato: 'Equipamento em comodato, mensalidade por 12 meses.',
  acesso: 'Catracas com pagamento único. A licença TopAcesso é mensal e cobre 2 equipamentos.',
  servicos: 'Cobrados uma vez por unidade.',
};

const inputStyle = { background: 'var(--erp-surface-2)', border: '1px solid var(--erp-border)', color: 'var(--erp-text)' };

interface OptionState {
  label: string;
  employees: string;
  quantities: Record<string, number>;
}

const newOption = (label: string, base?: OptionState): OptionState => ({ label, employees: base?.employees ?? '', quantities: { ...(base?.quantities ?? {}) } });

type RawOption = { label?: string; employees?: number | null; items?: { id: string; quantity: number }[] };

function optionsFrom(input: RawOption & { options?: RawOption[] }): OptionState[] {
  const toState = (o: RawOption, i: number): OptionState => ({
    label: o.label || `Opção ${i + 1}`,
    employees: o.employees ? String(o.employees) : '',
    quantities: Object.fromEntries((o.items ?? []).map((item) => [item.id, item.quantity])),
  });
  return input.options && input.options.length > 1 ? input.options.map(toState) : [toState({ ...input, label: 'Opção 1' }, 0)];
}

function leadLabel(lead: LeadOption) {
  return lead.company ? `${lead.company} - ${lead.name}` : lead.name;
}

function errorMessage(error: unknown, fallback: string) {
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  return typeof detail === 'string' ? detail : fallback;
}

export default function OrcamentoPage() {
  const [searchParams] = useSearchParams();
  const editId = Number(searchParams.get('proposta')) || null;
  const [request, setRequest] = useState('');
  const [interpreting, setInterpreting] = useState(false);
  const [aiMessage, setAiMessage] = useState('');
  const [clientInfo, setClientInfo] = useState<ClientInfo>({});
  const [showClientInfo, setShowClientInfo] = useState(false);
  const [saved, setSaved] = useState<ProposalWithQuote | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [sharing, setSharing] = useState(false);
  const canShare = useMemo(() => deviceSharesFiles(), []);
  // No celular o resumo fica no fim de uma pagina longa. A barra fixa com os
  // totais aparece enquanto ele esta fora da tela.
  const summaryRef = useRef<HTMLDivElement>(null);
  const [summaryInView, setSummaryInView] = useState(false);
  const [table, setTable] = useState<PriceTable | null>(null);
  const [loadError, setLoadError] = useState('');
  const [leads, setLeads] = useState<LeadOption[]>([]);
  const [leadSearch, setLeadSearch] = useState('');
  const [leadId, setLeadId] = useState('');
  const [client, setClient] = useState('');
  // logo do cliente (data URL); só vai ao backend quando muda
  const [clientLogo, setClientLogo] = useState<string | null>(null);
  const [logoChanged, setLogoChanged] = useState(false);
  const [logoError, setLogoError] = useState('');
  // cada opção é uma proposta alternativa (ex.: "Só o app" x "Tudo incluso"), com seus próprios itens
  const [options, setOptions] = useState<OptionState[]>([newOption('Opção 1')]);
  const [activeOpt, setActiveOpt] = useState(0);
  const currentIndex = Math.min(activeOpt, options.length - 1);
  const employees = options[currentIndex].employees;
  const quantities = options[currentIndex].quantities;
  const updateCurrent = (patch: Partial<OptionState>) => setOptions((prev) => prev.map((o, i) => (i === currentIndex ? { ...o, ...patch } : o)));
  const setEmployees = (value: string) => updateCurrent({ employees: value });
  const setQuantities = (next: Record<string, number> | ((prev: Record<string, number>) => Record<string, number>)) =>
    setOptions((prev) => prev.map((o, i) => (i === currentIndex ? { ...o, quantities: typeof next === 'function' ? next(o.quantities) : next } : o)));
  const [discount, setDiscount] = useState('');
  const [discountTarget, setDiscountTarget] = useState<DiscountTarget>('ambos');
  const [validityDays, setValidityDays] = useState('15');
  const [paymentTerms, setPaymentTerms] = useState('');
  const [notes, setNotes] = useState('');
  const [fullQuote, setQuote] = useState<Quote | null>(null);
  // o resumo mostra a opção aberta
  const quote: Quote | null = fullQuote ? ((fullQuote.options?.[currentIndex] as Quote | undefined) ?? fullQuote) : null;
  const [calcError, setCalcError] = useState('');
  const [showMargin, setShowMargin] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState('');
  const requestId = useRef(0);

  useEffect(() => {
    api.get('/proposals/price-table')
      .then(({ data }) => setTable(data))
      .catch(() => setLoadError('Não consegui carregar a tabela de preços. Confira se o backend está no ar.'));
    api.get('/leads')
      .then(({ data }) => setLeads(Array.isArray(data) ? data : []))
      .catch(() => setLeads([]));
  }, []);

  const employeesNumber = Number(employees.replace(/\D/g, '')) || 0;
  const discountNumber = Math.min(100, Math.max(0, Number(discount.replace(',', '.')) || 0));

  // opção destacada como "Recomendada" no PDF (só com mais de uma opção)
  const [recommended, setRecommended] = useState<number | null>(null);

  const quoteInput = useMemo(() => {
    const toItems = (q: Record<string, number>) => Object.entries(q).filter(([, qty]) => qty > 0).map(([id, quantity]) => ({ id, quantity }));
    const toEmployees = (e: string) => Number(e.replace(/\D/g, '')) || null;
    return {
    employees: toEmployees(options[0].employees),
    items: toItems(options[0].quantities),
    options: options.length > 1 ? options.map((o, i) => ({ label: o.label.trim() || `Opção ${i + 1}`, employees: toEmployees(o.employees), items: toItems(o.quantities) })) : [],
    recommended_option: options.length > 1 && recommended !== null && recommended < options.length ? recommended : null,
    discount_percent: discountNumber,
    discount_target: discountTarget,
    validity_days: Math.max(1, Number(validityDays) || 15),
    payment_terms: paymentTerms.trim() || null,
    client_info: Object.fromEntries(Object.entries(clientInfo).filter(([, v]) => v && v.trim())) as ClientInfo,
  };
  }, [options, recommended, discountNumber, discountTarget, validityDays, paymentTerms, clientInfo]);

  // editar um orçamento já salvo: /comercial/orcamento?proposta=ID
  useEffect(() => {
    if (!editId) return;
    api.get(`/proposals/${editId}`).then(({ data }: { data: ProposalWithQuote }) => {
      setClient(data.client);
      setClientLogo(data.client_logo ?? null);
      setLogoChanged(false);
      setNotes(data.notes ?? '');
      setLeadId(data.lead_id ? String(data.lead_id) : '');
      const input = data.quote?.input;
      if (!input) return;
      setOptions(optionsFrom(input));
      setRecommended(input.recommended_option ?? null);
      setActiveOpt(0);
      setDiscount(input.discount_percent ? String(input.discount_percent).replace('.', ',') : '');
      setDiscountTarget(input.discount_target);
      setValidityDays(String(input.validity_days || 15));
      setPaymentTerms(input.payment_terms ?? '');
      setClientInfo(input.client_info ?? {});
    }).catch(() => setSaveError('Não encontrei a proposta para editar.'));
  }, [editId]);

  async function interpret() {
    if (request.trim().length < 3) return;
    setInterpreting(true);
    setAiMessage('');
    try {
      const { data } = await api.post('/proposals/interpret', { text: request.trim() });
      if (data.client) setClient(data.client);
      setClientInfo((prev) => ({ ...prev, ...Object.fromEntries(Object.entries(data.client_info ?? {}).filter(([, v]) => v)) }));
      setOptions(optionsFrom(data));
      setActiveOpt(0);
      setDiscount(data.discount_percent ? String(data.discount_percent).replace('.', ',') : '');
      setDiscountTarget(data.discount_target ?? 'ambos');
      setValidityDays(String(data.validity_days || 15));
      setPaymentTerms(data.payment_terms ?? '');
      if (Object.values(data.client_info ?? {}).some(Boolean)) setShowClientInfo(true);
      setAiMessage(data.notes ? `Pronto. Atenção: ${data.notes}` : 'Pronto. Confira os itens e os valores abaixo antes de salvar.');
    } catch (error) {
      setAiMessage(errorMessage(error, 'Não consegui ler o pedido agora. Preencha os itens à mão.'));
    } finally {
      setInterpreting(false);
    }
  }

  // o cálculo é sempre do backend: a tela só mostra o que será salvo
  useEffect(() => {
    if (!table) return;
    const current = ++requestId.current;
    const timer = window.setTimeout(() => {
      api.post('/proposals/quote', quoteInput)
        .then(({ data }) => { if (current === requestId.current) { setQuote(data); setCalcError(''); } })
        .catch(() => { if (current === requestId.current) setCalcError('Falha ao calcular o orçamento.'); });
    }, 200);
    return () => window.clearTimeout(timer);
  }, [quoteInput, table]);

  const tier = useMemo(() => table?.software_tiers.find((t) => employeesNumber >= t.min && employeesNumber <= t.max) ?? null, [table, employeesNumber]);

  const availableLeads = useMemo(() => {
    const query = leadSearch.trim().toLowerCase();
    if (!query) return [];
    return leads
      .filter((lead) => lead.stage !== 'perdido')
      .filter((lead) => lead.name.toLowerCase().includes(query) || (lead.company ?? '').toLowerCase().includes(query) || (lead.email ?? '').toLowerCase().includes(query))
      .slice(0, 8);
  }, [leads, leadSearch]);

  function setQty(id: string, value: number) {
    setQuantities((prev) => ({ ...prev, [id]: Math.max(0, Math.min(9999, value)) }));
  }

  const turnstiles = Object.entries(quantities).filter(([id]) => id.startsWith('ac_catraca')).reduce((sum, [, qty]) => sum + qty, 0);
  const licensesNeeded = Math.ceil(turnstiles / 2);

  // nova opção começa vazia: cada opção tem o próprio nº de funcionários e itens
  function addOption() {
    setOptions((prev) => [...prev, newOption(`Opção ${prev.length + 1}`)]);
    setActiveOpt(options.length);
  }

  function duplicateOption() {
    setOptions((prev) => [...prev, newOption(`${prev[currentIndex].label} (cópia)`, prev[currentIndex])]);
    setActiveOpt(options.length);
  }

  // atalhos de montagem da opção aberta; mantém o nº de funcionários
  const DEVICE_IDS = ['vd_leitora_facial', 'cd_leitora_facial'];
  function applyKit(kit: 'app' | 'comodato' | 'venda') {
    const label = { app: 'Só app', comodato: 'Leitor facial (comodato)', venda: 'Leitor facial (venda)' }[kit];
    setOptions((prev) => prev.map((o, i) => {
      if (i !== currentIndex) return o;
      const rest = Object.fromEntries(Object.entries(o.quantities).filter(([id]) => !DEVICE_IDS.includes(id)));
      const quantities = kit === 'app' ? rest : { ...rest, [kit === 'venda' ? 'vd_leitora_facial' : 'cd_leitora_facial']: Math.max(1, o.quantities.vd_leitora_facial ?? 0, o.quantities.cd_leitora_facial ?? 0) };
      const autoLabel = /^Opção \d+$/.test(o.label) || ['Só app', 'Só o app', 'Leitor facial', 'Leitor facial (comodato)', 'Leitor facial (venda)'].includes(o.label);
      return { ...o, quantities, label: autoLabel ? label : o.label };
    }));
  }

  function removeOption(index: number) {
    setOptions((prev) => prev.filter((_, i) => i !== index));
    setRecommended((r) => (r === null || r === index ? null : r > index ? r - 1 : r));
    setActiveOpt(0);
  }

  // atalho do pedido mais comum: o mesmo nº de funcionários com e sem aparelho
  function presetAppVsFull() {
    const emp = employees || options[0].employees;
    setOptions([
      { label: 'Só o app', employees: emp, quantities: {} },
      { label: 'Leitor facial', employees: emp, quantities: { cd_leitora_facial: 1 } },
    ]);
    setActiveOpt(0);
  }

  function reset() {
    setOptions([newOption('Opção 1')]);
    setRecommended(null);
    setActiveOpt(0);
    setDiscount('');
    setDiscountTarget('ambos');
    setPaymentTerms('');
    setNotes('');
    setClient('');
    setLeadId('');
    setLeadSearch('');
    setClientInfo({});
    setClientLogo(null);
    setLogoChanged(false);
    setLogoError('');
    setRequest('');
    setAiMessage('');
    setSaved(null);
  }

  function pickLogo(file: File | undefined) {
    setLogoError('');
    if (!file) return;
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) { setLogoError('Use PNG, JPG ou WEBP.'); return; }
    if (file.size > 3 * 1024 * 1024) { setLogoError('O logo passa de 3 MB.'); return; }
    const reader = new FileReader();
    reader.onload = () => { setClientLogo(String(reader.result)); setLogoChanged(true); };
    reader.onerror = () => setLogoError('Não consegui ler o arquivo.');
    reader.readAsDataURL(file);
  }

  async function save(): Promise<ProposalWithQuote | null> {
    setSaveError('');
    if (!client.trim()) { setSaveError('Informe o cliente antes de salvar.'); return null; }
    const empty = options.findIndex((o) => !(Number(o.employees) > 0) && !Object.values(o.quantities).some((q) => q > 0));
    if (empty >= 0) { setSaveError(options.length > 1 ? `A opção "${options[empty].label}" está vazia: informe funcionários ou itens, ou remova.` : 'Adicione pelo menos um item ao orçamento.'); return null; }
    setSaving(true);
    try {
      const body = {
        client: client.trim(),
        lead_id: leadId || null,
        title: 'Orçamento 4Core',
        notes: notes.trim() || null,
        quote: quoteInput,
        ...(logoChanged ? { client_logo: clientLogo ?? '' } : {}),
      };
      const targetId = saved?.id ?? editId;
      const { data } = targetId
        ? await api.patch(`/proposals/${targetId}`, body)
        : await api.post('/proposals', { ...body, status: 'elaboracao', next_action: 'Enviar proposta ao cliente' });
      setSaved(data);
      if (logoChanged) {
        setClientLogo(data.client_logo ?? null); // versão já recortada pelo backend
        setLogoChanged(false);
      }
      return data;
    } catch (error) {
      setSaveError(errorMessage(error, 'Não foi possível salvar o orçamento.'));
      return null;
    } finally {
      setSaving(false);
    }
  }

  // salva (cria ou atualiza) e já baixa o PDF com o que está na tela
  async function saveAndDownload() {
    const data = await save();
    if (!data) return;
    setDownloading(true);
    try {
      await downloadProposalPdf(data.id, data.client, data.code);
    } catch {
      setSaveError('A proposta foi salva, mas não consegui gerar o PDF.');
    } finally {
      setDownloading(false);
    }
  }

  // Manda o PDF da proposta ja salva pela folha de compartilhamento do
  // celular (WhatsApp). Um toque proprio, separado do "Gerar PDF": o
  // compartilhamento precisa de um toque recente e o salvar + gerar demora.
  async function sharePdf() {
    if (!saved) return;
    setSharing(true);
    try {
      await shareProposalPdf(saved.id, saved.client, saved.code);
    } catch {
      setSaveError('Não consegui gerar o PDF para enviar.');
    } finally {
      setSharing(false);
    }
  }

  useEffect(() => {
    const node = summaryRef.current;
    if (!node || typeof IntersectionObserver === 'undefined') return;
    const observer = new IntersectionObserver(([entry]) => setSummaryInView(entry.isIntersecting), { threshold: 0.15 });
    observer.observe(node);
    return () => observer.disconnect();
  }, [table]);

  if (loadError) return <Card padding="lg"><p className="text-sm" style={{ color: 'var(--erp-rose)' }}>{loadError}</p></Card>;
  if (!table) return <div className="space-y-3">{[1, 2, 3].map((i) => <div key={i} className="h-24 animate-pulse rounded-2xl" style={{ background: 'var(--erp-surface-2)' }} />)}</div>;

  const t = quote?.totals;

  return (
    <div className="space-y-6 pb-20 lg:pb-0">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'var(--erp-text)' }}>{editId ? 'Editar orçamento' : 'Calculadora de orçamento'}</h1>
          <p className="text-sm" style={{ color: 'var(--erp-text-muted)' }}>Tabela de preços {table.version}</p>
        </div>
        <button type="button" onClick={reset} className="flex items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-medium" style={{ ...inputStyle, background: 'var(--erp-surface)' }}>
          <RotateCcw size={14} /> Limpar
        </button>
      </div>

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_380px]">
        <div className="space-y-4">
          <Card padding="lg">
            <h2 className="mb-1 flex items-center gap-2 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}><Sparkles size={15} /> Descreva o pedido</h2>
            <p className="mb-3 text-xs" style={{ color: 'var(--erp-text-muted)' }}>Escreva do seu jeito: cliente, CNPJ, endereço, responsável, nº de funcionários, equipamentos, comodato ou venda, desconto e pagamento. A IA preenche a calculadora e os valores saem da tabela.</p>
            <textarea rows={3} value={request} onChange={(e) => setRequest(e.target.value.slice(0, 4000))} onKeyDown={(e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) void interpret(); }} placeholder="Ex.: Zoe Pet Spa Ltda, CNPJ 45.303.407/0001-26, Rua das Conchas 2247, Natal/RN. 35 funcionários, 2 leitoras faciais em comodato e treinamento presencial. 10% de desconto nos equipamentos." className="block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
            <div className="mt-2 flex flex-wrap items-center gap-3">
              <button type="button" onClick={() => void interpret()} disabled={interpreting || request.trim().length < 3} className="flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium disabled:opacity-50" style={{ background: 'var(--erp-violet)', color: '#fff' }}>
                <Sparkles size={14} /> {interpreting ? 'Lendo o pedido...' : 'Montar orçamento'}
              </button>
              {aiMessage && <span className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>{aiMessage}</span>}
            </div>
          </Card>

          <Card padding="lg">
            <h2 className="mb-3 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Cliente</h2>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="relative">
                <div className="flex items-center gap-2 rounded-xl px-3 py-2" style={inputStyle}>
                  <Search size={14} style={{ color: 'var(--erp-text-muted)' }} />
                  <input placeholder="Buscar lead (opcional)" value={leadSearch} onChange={(e) => { setLeadSearch(e.target.value); setLeadId(''); }} className="min-w-0 flex-1 bg-transparent text-sm outline-none" />
                </div>
                {leadSearch && !leadId && availableLeads.length > 0 && (
                  <div className="absolute left-0 right-0 top-12 z-20 max-h-64 overflow-y-auto rounded-xl p-1 shadow-lg" style={{ background: 'var(--erp-surface)', border: '1px solid var(--erp-border)' }}>
                    {availableLeads.map((lead) => (
                      <button key={lead.id} type="button" onClick={() => { setLeadId(String(lead.id)); setLeadSearch(leadLabel(lead)); setClient(lead.company || lead.name); }} className="block w-full rounded-lg px-3 py-2 text-left text-sm hover:bg-[var(--erp-surface-2)]" style={{ color: 'var(--erp-text)' }}>
                        <span className="font-medium">{leadLabel(lead)}</span>
                        {lead.email && <span className="block text-xs" style={{ color: 'var(--erp-text-muted)' }}>{lead.email}</span>}
                      </button>
                    ))}
                  </div>
                )}
              </div>
              <input placeholder="Nome do cliente / empresa" value={client} onChange={(e) => setClient(e.target.value)} className="rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
            </div>
            <div className="mt-3 flex flex-wrap items-center gap-3">
              {clientLogo ? (
                <>
                  <div className="flex h-14 w-36 items-center justify-center rounded-xl bg-white p-2" style={{ border: '1px solid var(--erp-border)' }}>
                    <img src={clientLogo} alt={`Logo de ${client || 'cliente'}`} className="max-h-full max-w-full object-contain" />
                  </div>
                  <label className="cursor-pointer text-xs font-medium underline" style={{ color: 'var(--erp-violet-light)' }}>
                    Trocar
                    <input type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={(e) => { pickLogo(e.target.files?.[0]); e.target.value = ''; }} />
                  </label>
                  <button type="button" onClick={() => { setClientLogo(null); setLogoChanged(true); }} className="text-xs font-medium underline" style={{ color: 'var(--erp-text-muted)' }}>Remover</button>
                </>
              ) : (
                <label className="flex min-h-11 cursor-pointer items-center gap-2 rounded-xl px-3 py-2 text-sm" style={{ border: '1px dashed var(--erp-border-strong)', color: 'var(--erp-text-muted)' }}>
                  <ImagePlus size={15} /> Logo do cliente <span className="text-xs" style={{ color: 'var(--erp-text-dim)' }}>(opcional, vai na capa da proposta)</span>
                  <input type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={(e) => { pickLogo(e.target.files?.[0]); e.target.value = ''; }} />
                </label>
              )}
              {logoError && <span className="text-xs" style={{ color: 'var(--erp-rose)' }}>{logoError}</span>}
            </div>
            <button type="button" onClick={() => setShowClientInfo((v) => !v)} className="mt-3 flex items-center gap-1 text-xs font-medium" style={{ color: 'var(--erp-violet-light)' }}>
              <ChevronDown size={14} style={{ transform: showClientInfo ? 'rotate(180deg)' : undefined }} /> Dados para o contrato {Object.values(clientInfo).filter(Boolean).length > 0 && `(${Object.values(clientInfo).filter(Boolean).length} preenchidos)`}
            </button>
            {showClientInfo && (
              <div className="mt-3 grid gap-2 sm:grid-cols-2">
                {CLIENT_FIELDS.map((field) => (
                  <label key={field.key} className={`text-xs ${field.key === 'endereco' ? 'sm:col-span-2' : ''}`} style={{ color: 'var(--erp-text-muted)' }}>{field.label}
                    <input value={clientInfo[field.key] ?? ''} onChange={(e) => setClientInfo((prev) => ({ ...prev, [field.key]: e.target.value.slice(0, 200) }))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
                  </label>
                ))}
              </div>
            )}
          </Card>

          <Card padding="lg">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Opções da proposta ({options.length})</h2>
              <button type="button" onClick={presetAppVsFull} className="text-xs font-medium underline" style={{ color: 'var(--erp-violet-light)' }}>Só o app × Leitor facial</button>
            </div>
            <p className="mb-3 text-xs" style={{ color: 'var(--erp-text-muted)' }}>Monte uma opção, clique em "Nova opção" e monte a próxima. Cada uma vira um cartão lado a lado no PDF; o cliente escolhe uma e o contrato sai dela.</p>
            <div className="flex flex-wrap items-center gap-2">
              {options.map((opt, index) => {
                const on = index === currentIndex;
                const optTotals = fullQuote?.options?.[index]?.totals ?? (options.length === 1 ? fullQuote?.totals : undefined);
                return (
                  <div key={index} className="flex items-center gap-1 rounded-xl px-2 py-1.5" style={{ background: on ? 'var(--erp-violet-soft)' : 'var(--erp-surface-2)', border: on ? '1px solid var(--erp-violet)' : '1px solid var(--erp-border)' }}>
                    {on ? (
                      <input aria-label="Nome da opção" value={opt.label} onChange={(e) => updateCurrent({ label: e.target.value.slice(0, 80) })} className="w-32 bg-transparent text-sm font-medium outline-none" style={{ color: 'var(--erp-text)' }} />
                    ) : (
                      <button type="button" onClick={() => setActiveOpt(index)} className="text-sm" style={{ color: 'var(--erp-text-muted)' }}>{opt.label || `Opção ${index + 1}`}</button>
                    )}
                    {recommended === index && <Star size={12} fill="currentColor" aria-label="Recomendada" style={{ color: 'var(--erp-violet-light)' }} />}
                    {optTotals && <span className="text-xs tabular-nums" style={{ color: 'var(--erp-text-muted)' }}>{optTotals.monthly_final ? `${money(optTotals.monthly_final)}/mês` : money(optTotals.one_time_final)}</span>}
                    {options.length > 1 && <button type="button" aria-label={`Remover ${opt.label}`} onClick={() => removeOption(index)} className="ml-1 text-xs" style={{ color: 'var(--erp-text-dim)' }}>×</button>}
                  </div>
                );
              })}
              {options.length < 4 && (
                <>
                  <button type="button" onClick={addOption} className="flex items-center gap-1 rounded-xl px-3 py-1.5 text-sm font-medium" style={{ border: '1px dashed var(--erp-violet)', color: 'var(--erp-violet-light)' }}>
                    <Plus size={13} /> Nova opção
                  </button>
                  <button type="button" onClick={duplicateOption} className="flex items-center gap-1 rounded-xl px-3 py-1.5 text-sm" style={{ border: '1px dashed var(--erp-border-strong)', color: 'var(--erp-text-muted)' }}>
                    <Copy size={13} /> Duplicar
                  </button>
                </>
              )}
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-2 border-t pt-3" style={{ borderColor: 'var(--erp-border)' }}>
              <span className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Montar "{options[currentIndex].label}" como:</span>
              {([['app', 'Só app'], ['comodato', 'App + leitor facial (comodato)'], ['venda', 'App + leitor facial (venda)']] as const).map(([kit, text]) => (
                <button key={kit} type="button" onClick={() => applyKit(kit)} className="rounded-lg px-2.5 py-1 text-xs" style={{ background: 'var(--erp-surface-2)', border: '1px solid var(--erp-border)', color: 'var(--erp-text)' }}>{text}</button>
              ))}
              {options.length > 1 && (
                <button type="button" aria-pressed={recommended === currentIndex} onClick={() => setRecommended((r) => (r === currentIndex ? null : currentIndex))} className="ml-auto flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium" style={recommended === currentIndex ? { background: 'var(--erp-violet)', color: '#fff', border: '1px solid var(--erp-violet)' } : { border: '1px solid var(--erp-violet)', color: 'var(--erp-violet-light)' }}>
                  <Star size={12} fill={recommended === currentIndex ? 'currentColor' : 'none'} /> {recommended === currentIndex ? 'Recomendada no PDF' : 'Marcar como recomendada'}
                </button>
              )}
            </div>
          </Card>

          <Card padding="lg">
            <div className="mb-3 flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>{table.categories.software}{options.length > 1 ? ` · ${options[currentIndex].label}` : ''}</h2>
              <span className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Pacote mensal pela faixa de funcionários</span>
            </div>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
              <label className="flex items-center gap-2 rounded-xl px-3 py-2 sm:w-56" style={inputStyle}>
                <Users size={14} style={{ color: 'var(--erp-text-muted)' }} />
                <input inputMode="numeric" placeholder="Nº de funcionários" value={employees} onChange={(e) => setEmployees(e.target.value.replace(/\D/g, '').slice(0, 7))} className="min-w-0 flex-1 bg-transparent text-sm outline-none" />
              </label>
              <div className="text-sm" style={{ color: 'var(--erp-text-muted)' }}>
                {employeesNumber === 0 ? 'Sem software no orçamento.' : tier ? <><strong style={{ color: 'var(--erp-text)' }}>{money(tier.price)}/mês</strong> · faixa {tier.label}</> : <span style={{ color: 'var(--erp-amber)' }}>Acima de 1.000 funcionários: sob consulta.</span>}
              </div>
            </div>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {table.software_tiers.map((item) => {
                const active = tier?.min === item.min;
                return (
                  <button key={item.min} type="button" onClick={() => setEmployees(String(item.max))} className="rounded-lg px-2.5 py-1 text-xs tabular-nums" style={{ background: active ? 'var(--erp-violet)' : 'var(--erp-surface-2)', color: active ? '#fff' : 'var(--erp-text-muted)', border: '1px solid var(--erp-border)' }} title={`${money(item.price_per_employee)} por funcionário`}>
                    {item.min}–{item.max.toLocaleString('pt-BR')} · {money(item.price)}
                  </button>
                );
              })}
            </div>
          </Card>

          {SECTION_ORDER.map((category) => {
            const items = table.items.filter((item) => item.category === category);
            return (
              <Card key={category} padding="lg">
                <div className="mb-3 flex flex-col gap-0.5 sm:flex-row sm:items-center sm:justify-between">
                  <h2 className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>{table.categories[category]}</h2>
                  <span className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>{SECTION_HINT[category]}</span>
                </div>
                <div className="divide-y" style={{ borderColor: 'var(--erp-border)' }}>
                  {items.map((item) => {
                    const qty = quantities[item.id] ?? 0;
                    return (
                      <div key={item.id} className="flex flex-wrap items-center gap-x-3 gap-y-2 py-2.5" style={{ borderColor: 'var(--erp-border)' }}>
                        <div className="min-w-0 flex-1 basis-full sm:basis-0">
                          <div className="text-sm font-medium" style={{ color: 'var(--erp-text)' }}>{item.name}</div>
                          <div className="text-xs tabular-nums" style={{ color: 'var(--erp-text-muted)' }}>
                            {money(item.price)}{item.billing === 'mensal' ? '/mês' : ''}
                            {item.payoff ? ` · quitação ${money(item.payoff)}` : ''}
                            {showMargin && item.cost > 0 && ` · custo ${money(item.cost)}${item.billing === 'mensal' ? '/mês' : ''}`}
                          </div>
                          {item.id === 'ac_topacesso_licenca' && licensesNeeded > 0 && qty < licensesNeeded && (
                            <button type="button" onClick={() => setQty(item.id, licensesNeeded)} className="mt-1 text-xs font-medium underline" style={{ color: 'var(--erp-amber)' }}>
                              {turnstiles} catraca(s) pedem {licensesNeeded} licença(s): ajustar
                            </button>
                          )}
                        </div>
                        <div className="flex items-center gap-1">
                          <button type="button" aria-label={`Diminuir ${item.name}`} onClick={() => setQty(item.id, qty - 1)} disabled={qty === 0} className="grid h-11 w-11 place-items-center rounded-lg disabled:opacity-40 sm:h-8 sm:w-8" style={inputStyle}><Minus size={14} /></button>
                          <input aria-label={`Quantidade de ${item.name}`} inputMode="numeric" value={qty || ''} placeholder="0" onChange={(e) => setQty(item.id, Number(e.target.value.replace(/\D/g, '')) || 0)} className="h-11 w-14 rounded-lg sm:h-8 text-center text-sm tabular-nums outline-none" style={inputStyle} />
                          <button type="button" aria-label={`Aumentar ${item.name}`} onClick={() => setQty(item.id, qty + 1)} className="grid h-11 w-11 place-items-center rounded-lg sm:h-8 sm:w-8" style={inputStyle}><Plus size={14} /></button>
                        </div>
                        <div className="ml-auto w-28 text-right text-sm font-semibold tabular-nums" style={{ color: qty ? 'var(--erp-text)' : 'var(--erp-text-dim)' }}>
                          {money(item.price * qty)}{item.billing === 'mensal' && qty ? '/mês' : ''}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </Card>
            );
          })}

          <Card padding="lg">
            <h2 className="mb-3 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Condições</h2>
            <div className="grid gap-3 sm:grid-cols-3">
              <label className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Desconto (%)
                <input inputMode="decimal" placeholder="0" value={discount} onChange={(e) => setDiscount(e.target.value.replace(/[^\d,.]/g, '').slice(0, 5))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
              </label>
              <label className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Aplicar desconto em
                <select value={discountTarget} onChange={(e) => setDiscountTarget(e.target.value as DiscountTarget)} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle}>
                  <option value="ambos">À vista e mensal</option>
                  <option value="unico">Só no valor à vista</option>
                  <option value="mensal">Só na mensalidade</option>
                </select>
              </label>
              <label className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Validade (dias)
                <input inputMode="numeric" value={validityDays} onChange={(e) => setValidityDays(e.target.value.replace(/\D/g, '').slice(0, 3))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
              </label>
              <label className="text-xs sm:col-span-3" style={{ color: 'var(--erp-text-muted)' }}>Forma de pagamento
                <input placeholder="Ex.: equipamentos em 3x no boleto, mensalidade todo dia 10" value={paymentTerms} onChange={(e) => setPaymentTerms(e.target.value.slice(0, 500))} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
              </label>
              <label className="text-xs sm:col-span-3" style={{ color: 'var(--erp-text-muted)' }}>Observações internas
                <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} className="mt-1 block w-full rounded-xl px-3 py-2 text-sm outline-none" style={inputStyle} />
              </label>
            </div>
          </Card>
        </div>

        <div ref={summaryRef} id="resumo-orcamento" className="scroll-mt-20 lg:sticky lg:top-4 lg:self-start">
          <Card padding="lg">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-sm font-semibold" style={{ color: 'var(--erp-text)' }}><Calculator size={15} /> Resumo{options.length > 1 ? ` · ${options[currentIndex].label}` : ''}</h2>
              <button type="button" onClick={() => setShowMargin((v) => !v)} className="flex items-center gap-1 text-xs" style={{ color: 'var(--erp-text-muted)' }}>
                {showMargin ? <EyeOff size={13} /> : <Eye size={13} />} {showMargin ? 'Ocultar margem' : 'Ver margem'}
              </button>
            </div>

            {!quote || quote.lines.length === 0 ? (
              <p className="py-6 text-center text-sm" style={{ color: 'var(--erp-text-muted)' }}>Informe os funcionários ou adicione itens.</p>
            ) : (
              <ul className="mb-4 space-y-2">
                {quote.lines.map((line) => (
                  <li key={line.id} className="flex items-start justify-between gap-3 text-sm">
                    <span className="min-w-0" style={{ color: 'var(--erp-text)' }}>
                      {line.quantity > 1 && <span className="tabular-nums" style={{ color: 'var(--erp-text-muted)' }}>{line.quantity}× </span>}
                      {line.name}
                      {line.detail && <span className="block text-xs" style={{ color: 'var(--erp-text-muted)' }}>{line.detail}</span>}
                    </span>
                    <span className="shrink-0 tabular-nums" style={{ color: 'var(--erp-text)' }}>{money(line.total)}{line.billing === 'mensal' ? '/mês' : ''}</span>
                  </li>
                ))}
              </ul>
            )}

            {t && (
              <div className="space-y-2 border-t pt-3 text-sm" style={{ borderColor: 'var(--erp-border)' }}>
                <Row label="À vista" value={money(t.one_time)} />
                {t.discount_one_time > 0 && <Row label={`Desconto ${discountNumber}%`} value={`− ${money(t.discount_one_time)}`} tone="var(--erp-emerald)" />}
                <Row label="Mensal" value={`${money(t.monthly)}/mês`} />
                {t.discount_monthly > 0 && <Row label={`Desconto ${discountNumber}%`} value={`− ${money(t.discount_monthly)}/mês`} tone="var(--erp-emerald)" />}
                <div className="mt-3 grid grid-cols-2 gap-2">
                  <Total label="Total à vista" value={money(t.one_time_final)} />
                  <Total label="Mensalidade" value={money(t.monthly_final)} />
                </div>
                <div className="rounded-xl px-3 py-2.5" style={{ background: 'var(--erp-violet)', color: '#fff' }}>
                  <div className="text-xs opacity-80">Valor do 1º ano (à vista + 12 mensalidades)</div>
                  <div className="text-xl font-bold tabular-nums">{money(t.first_year)}</div>
                </div>
                {t.comodato_months && <p className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Comodato com contrato de {t.comodato_months} meses.</p>}
              </div>
            )}

            {showMargin && quote && quote.lines.length > 0 && (
              <div className="mt-3 space-y-1.5 rounded-xl p-3 text-xs" style={{ background: 'var(--erp-surface-2)', color: 'var(--erp-text-muted)' }}>
                <div className="font-semibold" style={{ color: 'var(--erp-text)' }}>Interno: não vai para o cliente</div>
                <Row label="Custo à vista" value={money(quote.internal.cost_one_time)} small />
                <Row label="Margem à vista" value={pct(quote.internal.margin_one_time)} small />
                <Row label="Custo mensal" value={`${money(quote.internal.cost_monthly)}/mês`} small />
                <Row label="Margem mensal" value={pct(quote.internal.margin_monthly)} small />
              </div>
            )}

            {options.length > 1 && (
              <div className="mt-4 space-y-1.5 border-t pt-3" style={{ borderColor: 'var(--erp-border)' }}>
                <div className="text-xs font-semibold" style={{ color: 'var(--erp-text)' }}>Opções nesta proposta</div>
                {options.map((opt, index) => {
                  const ot = fullQuote?.options?.[index]?.totals;
                  const on = index === currentIndex;
                  return (
                    <button key={index} type="button" onClick={() => setActiveOpt(index)} className="flex w-full items-center justify-between gap-3 rounded-xl px-3 py-2 text-left text-sm" style={{ background: on ? 'var(--erp-violet-soft)' : 'var(--erp-surface-2)', border: on ? '1px solid var(--erp-violet)' : '1px solid transparent' }}>
                      <span className="min-w-0" style={{ color: 'var(--erp-text)' }}>
                        <span className="font-medium">{index + 1}. {opt.label}{recommended === index ? ' · recomendada' : ''}</span>
                        <span className="block text-xs" style={{ color: 'var(--erp-text-muted)' }}>{opt.employees ? `${opt.employees} funcionários` : 'sem software'}</span>
                      </span>
                      <span className="shrink-0 text-right text-xs tabular-nums" style={{ color: 'var(--erp-text)' }}>
                        {ot ? <>{ot.monthly_final > 0 && <span className="block font-semibold">{money(ot.monthly_final)}/mês</span>}{ot.one_time_final > 0 && <span className="block">{money(ot.one_time_final)} à vista</span>}{!ot.monthly_final && !ot.one_time_final && '—'}</> : '…'}
                      </span>
                    </button>
                  );
                })}
              </div>
            )}

            {(fullQuote?.warnings ?? []).map((warning) => (
              <div key={warning} className="mt-3 flex gap-2 rounded-xl p-2.5 text-xs" style={{ background: 'var(--erp-amber-soft)', border: '1px solid var(--erp-amber-border)', color: 'var(--erp-amber)' }}>
                <AlertTriangle size={14} className="mt-0.5 shrink-0" /> {warning}
              </div>
            ))}
            {calcError && <p className="mt-3 text-xs" style={{ color: 'var(--erp-rose)' }}>{calcError}</p>}
            {saveError && <p className="mt-3 text-xs" style={{ color: 'var(--erp-rose)' }}>{saveError}</p>}

            <button type="button" onClick={() => void saveAndDownload()} disabled={saving || downloading} className="mt-4 flex min-h-11 w-full items-center justify-center gap-2 rounded-xl py-2.5 text-sm font-medium disabled:opacity-60" style={{ background: 'var(--erp-violet)', color: '#fff' }}>
              <Download size={14} /> {saving ? 'Salvando...' : downloading ? 'Gerando PDF...' : `Gerar PDF da proposta${options.length > 1 ? ` (${options.length} opções)` : ''}`}
            </button>
            <button type="button" onClick={() => void save()} disabled={saving} className="mt-2 flex min-h-11 w-full items-center justify-center gap-2 rounded-xl py-2 text-sm font-medium disabled:opacity-60" style={{ ...inputStyle, background: 'var(--erp-surface)' }}>
              <Save size={14} /> {saved || editId ? 'Salvar alterações' : 'Só salvar'}
            </button>

            {saved && (
              <div className="mt-3 space-y-2 rounded-xl p-3" style={{ background: 'var(--erp-emerald-soft)', border: '1px solid var(--erp-emerald-border)' }}>
                <p className="flex items-center gap-2 text-xs font-medium" style={{ color: 'var(--erp-emerald)' }}><CheckCircle2 size={14} /> Proposta #{saved.code} salva.</p>
                {canShare && (
                  <button type="button" onClick={() => void sharePdf()} disabled={sharing} className="flex min-h-11 w-full items-center justify-center gap-2 rounded-xl py-2 text-sm font-medium disabled:opacity-60" style={{ ...inputStyle, background: 'var(--erp-surface)' }}>
                    <Send size={14} /> {sharing ? 'Gerando PDF...' : 'Enviar PDF (WhatsApp, e-mail)'}
                  </button>
                )}
                <Link to={`/comercial/propostas/${saved.id}/contrato`} className="flex min-h-11 w-full items-center justify-center gap-2 rounded-xl py-2 text-sm font-medium" style={{ ...inputStyle, background: 'var(--erp-surface)' }}>
                  <FileSignature size={14} /> Gerar contrato
                </Link>
              </div>
            )}
          </Card>
        </div>
      </div>

      {t && quote && quote.lines.length > 0 && !summaryInView && (
        <div
          className="fixed inset-x-3 z-40 flex items-center gap-3 rounded-2xl border bg-white px-3.5 py-2.5 lg:hidden"
          style={{ bottom: 'calc(4.9rem + env(safe-area-inset-bottom))', borderColor: 'var(--erp-border-strong)', boxShadow: 'var(--erp-shadow-float)' }}
        >
          <div className="min-w-0 flex-1 text-xs leading-tight" style={{ color: 'var(--erp-text-muted)' }}>
            {t.monthly_final > 0 && <div><span className="text-sm font-semibold tabular-nums" style={{ color: 'var(--erp-text)' }}>{money(t.monthly_final)}</span>/mês</div>}
            {t.one_time_final > 0 && <div><span className="text-sm font-semibold tabular-nums" style={{ color: 'var(--erp-text)' }}>{money(t.one_time_final)}</span> à vista</div>}
          </div>
          <button
            type="button"
            onClick={() => summaryRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })}
            className="flex min-h-11 shrink-0 items-center gap-2 rounded-xl px-4 text-sm font-semibold text-white"
            style={{ background: 'var(--erp-violet)' }}
          >
            <Calculator size={15} /> Resumo e PDF
          </button>
        </div>
      )}
    </div>
  );
}

function Row({ label, value, tone, small }: { label: string; value: string; tone?: string; small?: boolean }) {
  return (
    <div className={`flex justify-between gap-3 ${small ? 'text-xs' : ''}`}>
      <span style={{ color: 'var(--erp-text-muted)' }}>{label}</span>
      <span className="tabular-nums" style={{ color: tone ?? 'var(--erp-text)' }}>{value}</span>
    </div>
  );
}

function Total({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl px-3 py-2" style={{ background: 'var(--erp-surface-2)' }}>
      <div className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>{label}</div>
      <div className="font-semibold tabular-nums" style={{ color: 'var(--erp-text)' }}>{value}</div>
    </div>
  );
}
