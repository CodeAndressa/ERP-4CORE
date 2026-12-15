import { create } from 'zustand';

/** O evento que o Chrome/Edge do Android dispara quando o app pode ser
 *  instalado. Nao esta nos tipos do DOM porque nao e padrao W3C. */
export interface BeforeInstallPromptEvent extends Event {
  readonly platforms: string[];
  readonly userChoice: Promise<{ outcome: 'accepted' | 'dismissed'; platform: string }>;
  prompt(): Promise<void>;
}

const DISMISS_KEY = '4core.pwa.install_dismissed_at';
/** Depois de "Agora nao", o aviso so volta duas semanas depois. */
const DISMISS_FOR_MS = 14 * 24 * 60 * 60 * 1000;

function detectIos(): boolean {
  if (typeof navigator === 'undefined') return false;
  const ua = navigator.userAgent;
  // iPad com iPadOS 13+ se apresenta como Mac; o toque denuncia.
  return /iphone|ipad|ipod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
}

function detectStandalone(): boolean {
  if (typeof window === 'undefined') return false;
  const iosStandalone = (navigator as Navigator & { standalone?: boolean }).standalone === true;
  return iosStandalone || window.matchMedia('(display-mode: standalone)').matches;
}

function dismissedRecently(): boolean {
  const raw = localStorage.getItem(DISMISS_KEY);
  if (!raw) return false;
  return Date.now() - Number(raw) < DISMISS_FOR_MS;
}

interface PwaState {
  /** O pedido de instalacao guardado ate a usuaria tocar em "Instalar". */
  deferredPrompt: BeforeInstallPromptEvent | null;
  isIos: boolean;
  /** Aberto como app instalado (sem a barra do navegador). */
  isStandalone: boolean;
  /** "Agora nao" foi tocado ha menos de duas semanas. */
  dismissed: boolean;
  /** Dica do iPhone aberta pelo menu "Mais", mesmo depois de dispensada. */
  iosHelpOpen: boolean;
  install: () => Promise<boolean>;
  dismiss: () => void;
  openIosHelp: () => void;
  closeIosHelp: () => void;
}

export const usePwaStore = create<PwaState>((set, get) => ({
  deferredPrompt: null,
  isIos: detectIos(),
  isStandalone: detectStandalone(),
  dismissed: dismissedRecently(),
  iosHelpOpen: false,
  install: async () => {
    const prompt = get().deferredPrompt;
    if (!prompt) return false;
    await prompt.prompt();
    const { outcome } = await prompt.userChoice;
    // O evento so vale uma vez: aceito ou nao, descarta.
    set({ deferredPrompt: null });
    return outcome === 'accepted';
  },
  dismiss: () => {
    localStorage.setItem(DISMISS_KEY, String(Date.now()));
    set({ dismissed: true, iosHelpOpen: false });
  },
  openIosHelp: () => set({ iosHelpOpen: true }),
  closeIosHelp: () => set({ iosHelpOpen: false }),
}));

/** Liga os eventos do navegador ao estado. Chamado uma vez, no main.tsx,
 *  antes do React: o `beforeinstallprompt` pode chegar cedo e se perder. */
export function listenToInstallEvents() {
  window.addEventListener('beforeinstallprompt', (event) => {
    // Segura o mini-banner automatico do Chrome: o aviso e nosso.
    event.preventDefault();
    usePwaStore.setState({ deferredPrompt: event as BeforeInstallPromptEvent });
  });
  window.addEventListener('appinstalled', () => {
    usePwaStore.setState({ deferredPrompt: null, isStandalone: true });
  });
  window.matchMedia('(display-mode: standalone)').addEventListener?.('change', (event) => {
    usePwaStore.setState({ isStandalone: event.matches || detectStandalone() });
  });
}

/** Ha algo a oferecer: o pedido do Android ou a dica do iPhone. */
export function canOfferInstall(state: Pick<PwaState, 'deferredPrompt' | 'isIos' | 'isStandalone'>) {
  if (state.isStandalone) return false;
  return Boolean(state.deferredPrompt) || state.isIos;
}
