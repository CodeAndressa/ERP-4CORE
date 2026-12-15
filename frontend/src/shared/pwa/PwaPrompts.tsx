import { useEffect, useState, type ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { Download, RefreshCw, Share, SquarePlus, X } from 'lucide-react';
import { useRegisterSW } from 'virtual:pwa-register/react';
import { canOfferInstall, usePwaStore } from './usePwaStore';

/** De quanto em quanto tempo o app aberto pergunta se ha versao nova. Como
 *  app instalado ele fica dias aberto sem recarregar. */
const UPDATE_CHECK_MS = 60 * 60 * 1000;

/** Acima da barra inferior do celular (58px + respiro + area segura); no
 *  login, que nao tem barra, e no desktop, perto da borda. */
function bottomOffset(hasBottomNav: boolean) {
  return hasBottomNav ? 'calc(5.25rem + env(safe-area-inset-bottom))' : 'calc(1rem + env(safe-area-inset-bottom))';
}

function Card({ children, bottom, label }: { children: ReactNode; bottom: string; label: string }) {
  return (
    <motion.div
      role="dialog"
      aria-label={label}
      className="fixed inset-x-3 z-[55] mx-auto max-w-md rounded-2xl border bg-white p-3.5 lg:inset-x-auto lg:right-6 lg:w-[380px]"
      style={{ bottom, borderColor: 'var(--erp-border-strong)', boxShadow: 'var(--erp-shadow-float)' }}
      initial={{ y: 24, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      exit={{ y: 24, opacity: 0 }}
      transition={{ duration: 0.2 }}
    >
      {children}
    </motion.div>
  );
}

function AppIcon() {
  return <img src="/icons/pwa-192.png" alt="" width={44} height={44} className="h-11 w-11 shrink-0 rounded-xl" />;
}

/** Passo a passo do iPhone: o Safari nao tem botao de instalar, so o
 *  Compartilhar. */
function IosSteps() {
  return (
    <ol className="mt-2 grid gap-1.5 text-sm" style={{ color: 'var(--erp-text-muted)' }}>
      <li className="flex items-center gap-2">
        <span className="grid h-7 w-7 shrink-0 place-items-center rounded-lg" style={{ background: 'var(--erp-surface-2)', color: 'var(--erp-violet)' }}><Share size={15} aria-hidden /></span>
        <span>Toque em <strong style={{ color: 'var(--erp-text)' }}>Compartilhar</strong> na barra do Safari.</span>
      </li>
      <li className="flex items-center gap-2">
        <span className="grid h-7 w-7 shrink-0 place-items-center rounded-lg" style={{ background: 'var(--erp-surface-2)', color: 'var(--erp-violet)' }}><SquarePlus size={15} aria-hidden /></span>
        <span>Escolha <strong style={{ color: 'var(--erp-text)' }}>Adicionar à Tela de Início</strong>.</span>
      </li>
    </ol>
  );
}

export function PwaPrompts() {
  const { pathname } = useLocation();
  const onLogin = pathname.startsWith('/login');
  const { deferredPrompt, isIos, isStandalone, dismissed, iosHelpOpen, install, dismiss, closeIosHelp } = usePwaStore();
  const [hasBottomNav, setHasBottomNav] = useState(() => window.matchMedia('(max-width: 1023px)').matches);

  useEffect(() => {
    const query = window.matchMedia('(max-width: 1023px)');
    const update = () => setHasBottomNav(query.matches);
    query.addEventListener('change', update);
    return () => query.removeEventListener('change', update);
  }, []);

  const {
    needRefresh: [needRefresh, setNeedRefresh],
    updateServiceWorker,
  } = useRegisterSW({
    onRegisteredSW(_url, registration) {
      if (!registration) return;
      window.setInterval(() => {
        if (navigator.onLine) void registration.update();
      }, UPDATE_CHECK_MS);
    },
  });

  const bottom = bottomOffset(hasBottomNav && !onLogin);
  const showInstall = !onLogin && !dismissed && canOfferInstall({ deferredPrompt, isIos, isStandalone });

  return (
    <AnimatePresence>
      {needRefresh ? (
        <Card key="update" bottom={bottom} label="Versão nova do ERP">
          <div className="flex items-center gap-3">
            <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl" style={{ background: 'var(--erp-violet-soft)', color: 'var(--erp-violet)' }}><RefreshCw size={18} aria-hidden /></span>
            <div className="min-w-0 flex-1">
              <p className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Versão nova do ERP</p>
              <p className="text-xs" style={{ color: 'var(--erp-text-muted)' }}>Salve o que estiver fazendo e atualize.</p>
            </div>
          </div>
          <div className="mt-3 flex gap-2">
            <button type="button" onClick={() => setNeedRefresh(false)} className="min-h-11 flex-1 rounded-xl text-sm font-medium" style={{ background: 'var(--erp-surface-2)', color: 'var(--erp-text)' }}>Depois</button>
            <button type="button" onClick={() => void updateServiceWorker(true)} className="min-h-11 flex-1 rounded-xl text-sm font-semibold text-white" style={{ background: 'var(--erp-violet)' }}>Atualizar</button>
          </div>
        </Card>
      ) : iosHelpOpen && isIos && !isStandalone ? (
        <Card key="ios-help" bottom={bottom} label="Instalar no iPhone">
          <div className="flex items-start gap-3">
            <AppIcon />
            <div className="min-w-0 flex-1">
              <p className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Instalar no iPhone</p>
              <IosSteps />
            </div>
            <button type="button" onClick={closeIosHelp} aria-label="Fechar" className="-mr-1 -mt-1 grid h-11 w-11 shrink-0 place-items-center rounded-xl" style={{ color: 'var(--erp-text-muted)' }}><X size={18} /></button>
          </div>
        </Card>
      ) : showInstall ? (
        <Card key="install" bottom={bottom} label="Instalar o ERP">
          <div className="flex items-start gap-3">
            <AppIcon />
            <div className="min-w-0 flex-1">
              <p className="text-sm font-semibold" style={{ color: 'var(--erp-text)' }}>Instale o ERP no celular</p>
              {deferredPrompt ? (
                <p className="mt-0.5 text-xs" style={{ color: 'var(--erp-text-muted)' }}>Abre direto da tela inicial, em tela cheia, sem a barra do navegador.</p>
              ) : (
                <IosSteps />
              )}
            </div>
          </div>
          <div className="mt-3 flex gap-2">
            <button type="button" onClick={dismiss} className="min-h-11 flex-1 rounded-xl text-sm font-medium" style={{ background: 'var(--erp-surface-2)', color: 'var(--erp-text)' }}>{deferredPrompt ? 'Agora não' : 'Entendi'}</button>
            {deferredPrompt && (
              <button type="button" onClick={() => void install()} className="flex min-h-11 flex-1 items-center justify-center gap-2 rounded-xl text-sm font-semibold text-white" style={{ background: 'var(--erp-violet)' }}><Download size={16} aria-hidden />Instalar</button>
            )}
          </div>
        </Card>
      ) : null}
    </AnimatePresence>
  );
}
