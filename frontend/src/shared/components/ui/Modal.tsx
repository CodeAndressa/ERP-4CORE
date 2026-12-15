import { useEffect, type ReactNode } from 'react';
import { X } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';

interface ModalProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  description?: string;
  children: ReactNode;
  size?: 'sm' | 'md' | 'lg';
  footer?: ReactNode;
}

const sizes = { sm: 'max-w-sm', md: 'max-w-lg', lg: 'max-w-2xl' };

export function Modal({ open, onClose, title, description, children, size = 'md', footer }: ModalProps) {
  useEffect(() => {
    if (!open) return;
    const handler = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', handler);
    // Trava a rolagem de tras: no celular a pagina corria atras do modal.
    const previous = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', handler);
      document.body.style.overflow = previous;
    };
  }, [open, onClose]);

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          // z-[60]: acima da barra inferior do celular (z-50), que antes era
          // desenhada por cima do rodape do modal. No celular o modal vira
          // folha presa embaixo, ao alcance do polegar; do `sm` para cima,
          // volta a ser a caixa centralizada.
          className="fixed inset-0 z-[60] flex items-end justify-center sm:items-center sm:p-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          <div className="absolute inset-0 bg-violet-950/10 backdrop-blur-[2px]" onClick={onClose} />
          <motion.div
            className={`relative flex max-h-[92dvh] w-full flex-col ${sizes[size]} rounded-t-[22px] border border-violet-100 bg-white sm:max-h-[90dvh] sm:rounded-[22px]`}
            style={{ boxShadow: '0 18px 45px rgba(43,22,92,0.18)' }}
            initial={{ scale: 0.96, opacity: 0, y: 8 }}
            animate={{ scale: 1, opacity: 1, y: 0 }}
            exit={{ scale: 0.96, opacity: 0, y: 8 }}
            transition={{ type: 'spring', duration: 0.3 }}
          >
            {(title || description) && (
              <div className="flex shrink-0 items-start justify-between border-b border-violet-100 px-5 py-4 sm:px-6 sm:py-5">
                <div>
                  {title && <h2 className="text-base font-semibold text-slate-950">{title}</h2>}
                  {description && <p className="mt-1 text-sm text-slate-600">{description}</p>}
                </div>
                <button type="button" onClick={onClose} aria-label="Fechar" className="-mr-2 -mt-1 ml-4 flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-slate-500 transition-colors hover:bg-violet-50 hover:text-violet-700 sm:h-9 sm:w-9">
                  <X size={18} />
                </button>
              </div>
            )}
            {/* So o miolo rola: titulo e botoes ficam sempre a vista. */}
            <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain p-5 sm:p-6" style={footer ? undefined : { paddingBottom: 'max(1.25rem, env(safe-area-inset-bottom))' }}>{children}</div>
            {footer && (
              <div className="flex shrink-0 justify-end gap-3 border-t border-violet-100 px-5 py-4 sm:px-6" style={{ paddingBottom: 'max(1rem, env(safe-area-inset-bottom))' }}>
                {footer}
              </div>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
