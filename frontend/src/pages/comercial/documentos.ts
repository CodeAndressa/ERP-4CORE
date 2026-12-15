import { api } from '../../services/api';

export type Billing = 'unico' | 'mensal';
export type DiscountTarget = 'unico' | 'mensal' | 'ambos';

export interface ClientInfo {
  razao_social?: string;
  nome_fantasia?: string;
  cnpj?: string;
  endereco?: string;
  cidade_uf?: string;
  representante?: string;
  cargo?: string;
  cpf_representante?: string;
  email?: string;
  telefone?: string;
}

export const CLIENT_FIELDS: { key: keyof ClientInfo; label: string }[] = [
  { key: 'razao_social', label: 'Razão social' },
  { key: 'nome_fantasia', label: 'Nome fantasia' },
  { key: 'cnpj', label: 'CNPJ' },
  { key: 'endereco', label: 'Endereço completo' },
  { key: 'cidade_uf', label: 'Cidade/UF' },
  { key: 'representante', label: 'Representante legal' },
  { key: 'cargo', label: 'Cargo' },
  { key: 'cpf_representante', label: 'CPF do representante' },
  { key: 'email', label: 'E-mail' },
  { key: 'telefone', label: 'Telefone' },
];

export interface QuoteLine {
  id: string;
  category: string;
  name: string;
  quantity: number;
  unit_price: number;
  billing: Billing;
  total: number;
  cost_total: number;
  payoff_total?: number;
  detail?: string;
}

export interface QuoteInput {
  employees: number | null;
  items: { id: string; quantity: number }[];
  discount_percent: number;
  discount_target: DiscountTarget;
  validity_days: number;
  payment_terms: string | null;
  client_info: ClientInfo;
  options?: { label: string; employees: number | null; items: { id: string; quantity: number }[] }[];
  recommended_option?: number | null;
}

export interface Quote {
  label?: string;
  options?: Quote[];
  table_version: string;
  employees: number | null;
  lines: QuoteLine[];
  warnings: string[];
  discount_percent: number;
  discount_target: DiscountTarget;
  validity_days?: number;
  payment_terms?: string | null;
  client_info?: ClientInfo;
  input?: QuoteInput;
  totals: {
    one_time: number;
    monthly: number;
    discount_one_time: number;
    discount_monthly: number;
    one_time_final: number;
    monthly_final: number;
    first_year: number;
    comodato_months: number | null;
  };
  internal: {
    cost_one_time: number;
    cost_monthly: number;
    margin_one_time: number | null;
    margin_monthly: number | null;
  };
}

export interface ProposalWithQuote {
  id: number;
  code: string;
  client: string;
  value_total: number;
  status: string;
  notes?: string | null;
  lead_id?: string | null;
  quote: Quote | null;
  client_logo?: string | null;
  has_logo?: boolean;
  created_at?: string;
}

export const money = (value: number) => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value);

/** Baixa o PDF da proposta (modelo de 7 slides com o slide de preços preenchido). */
export async function downloadProposalPdf(id: number, client: string, code: string) {
  const { data } = await api.get(`/proposals/${id}/pdf`, { responseType: 'blob' });
  const url = URL.createObjectURL(new Blob([data], { type: 'application/pdf' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `Proposta 4Core - ${client} - ${code.replace('/', '-')}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 5000);
}
