import toast from 'react-hot-toast';
import { Send } from 'lucide-react';
import { usePwaStore } from './pwa/usePwaStore';

/** Entrega de arquivo gerado pela API (PDF da proposta, relatorio) no
 *  celular e no computador.
 *
 *  - Android e computador: download comum por link `download`. O Chrome do
 *    Android salva em Downloads, inclusive com o app instalado.
 *  - iPhone: a folha de compartilhamento do iOS, que tem "Salvar em Arquivos",
 *    WhatsApp e Mail. O link `download` com blob nao e confiavel no iOS,
 *    principalmente com o app aberto da Tela de Inicio, onde abre uma tela
 *    sem saida.
 *
 *  Compartilhar exige um toque "recente". Como o arquivo vem da rede, a
 *  espera pode passar do limite do navegador (o Safari e o mais estrito).
 *  Nesse caso aparece um aviso com o botao "Enviar PDF", e o toque nele e o
 *  gesto novo que o navegador pede. */

function fileFrom(blob: Blob, filename: string, type: string) {
  return new File([blob], filename, { type: blob.type || type });
}

export function canShareFile(file: File) {
  return typeof navigator !== 'undefined' && typeof navigator.canShare === 'function' && navigator.canShare({ files: [file] });
}

function isAbort(error: unknown) {
  return error instanceof DOMException && error.name === 'AbortError';
}

function isNotAllowed(error: unknown) {
  return error instanceof DOMException && error.name === 'NotAllowedError';
}

/** Download pelo link, para quem nao compartilha arquivo. */
export function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.rel = 'noopener';
  document.body.appendChild(link);
  link.click();
  link.remove();
  // Um minuto, nao cinco segundos: no Android o gerenciador de downloads le
  // o blob depois do clique e um revoke cedo gera arquivo vazio.
  window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

/** Abre a folha de compartilhamento; se o tempo do toque ja passou, deixa um
 *  aviso com botao para tentar de novo com um toque novo. */
async function shareWithRetry(file: File, title: string, text?: string): Promise<'shared' | 'cancelled' | 'deferred'> {
  try {
    await navigator.share({ files: [file], title, text });
    return 'shared';
  } catch (error) {
    if (isAbort(error)) return 'cancelled';
    if (!isNotAllowed(error)) throw error;
    toast(
      (current) => (
        <div className="flex items-center gap-3">
          <span className="text-sm">{file.name.endsWith('.pdf') ? 'PDF pronto.' : 'Arquivo pronto.'}</span>
          <button
            type="button"
            onClick={() => {
              toast.dismiss(current.id);
              navigator.share({ files: [file], title, text }).catch((retryError) => {
                if (!isAbort(retryError)) downloadBlob(file, file.name);
              });
            }}
            className="flex min-h-11 items-center gap-2 rounded-xl px-3 text-sm font-semibold text-white"
            style={{ background: 'var(--erp-violet)' }}
          >
            <Send size={15} aria-hidden />
            Enviar
          </button>
        </div>
      ),
      { duration: 15_000 },
    );
    return 'deferred';
  }
}

/** "Baixar": salva o arquivo. No iPhone vai pela folha de compartilhamento
 *  (Salvar em Arquivos). */
export async function saveFile(blob: Blob, filename: string, type = 'application/pdf') {
  const file = fileFrom(blob, filename, type);
  if (usePwaStore.getState().isIos && canShareFile(file)) {
    await shareWithRetry(file, filename);
    return;
  }
  downloadBlob(file, filename);
}

/** "Enviar": abre a folha de compartilhamento do celular com o arquivo, para
 *  mandar direto pelo WhatsApp. Onde nao da para compartilhar arquivo
 *  (Firefox, alguns computadores), baixa e avisa. */
export async function shareFile(blob: Blob, filename: string, options: { title: string; text?: string; type?: string }) {
  const file = fileFrom(blob, filename, options.type ?? 'application/pdf');
  if (!canShareFile(file)) {
    downloadBlob(file, filename);
    toast('Este navegador não envia arquivo direto. O PDF foi baixado: anexe pelo WhatsApp.', { duration: 6000 });
    return;
  }
  await shareWithRetry(file, options.title, options.text);
}

/** Este aparelho manda arquivo pela folha de compartilhamento? Serve para
 *  mostrar ou nao o botao "Enviar". */
export function deviceSharesFiles() {
  if (typeof navigator === 'undefined' || typeof navigator.canShare !== 'function') return false;
  try {
    return navigator.canShare({ files: [new File([''], 'teste.pdf', { type: 'application/pdf' })] });
  } catch {
    return false;
  }
}
