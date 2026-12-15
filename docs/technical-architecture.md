# Arquitetura técnica da solução

## Backend
- Python 3.11+
- FastAPI para API REST
- SQLAlchemy para ORM
- Pydantic para validação
- SQLite no MVP
- Alembic para migrations
- JWT simples para autenticação
- Pandas/OpenPyXL para importação/exportação
- ReportLab para PDF

## Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS
- Shadcn UI
- Axios
- React Router
- Recharts
- FullCalendar-like calendar placeholder

### App instalável no celular (PWA)
- `vite-plugin-pwa` gera o manifesto (`/manifest.webmanifest`) e o service worker (`/sw.js`) no `npm run build`. Configuração em `frontend/vite.config.ts`.
- O service worker guarda só o casco do app (HTML, JS, CSS, fontes, ícones e as imagens de `public/documentos`). **A API nunca passa por cache**: não há `runtimeCaching`, e as chamadas para `VITE_API_BASE_URL` (outro domínio) vão direto para a rede. Qualquer regra de cache nova para dados autenticados precisa de decisão explícita.
- Atualização com `registerType: 'prompt'`: depois de um deploy, o app aberto mostra "Versão nova do ERP" e só recarrega quando a usuária toca em "Atualizar". O app confere se há versão nova a cada hora.
- Ícones em `frontend/public/icons/` (192, 512, maskable e o `apple-touch-icon` de 180 px), gerados a partir de `public/logo-mark.png` sobre o degradê `#2b165c` → `#120224`.
- Instalação: o aviso "Instale o ERP no celular" aparece quando o Chrome/Edge do Android oferece (`beforeinstallprompt`); no iPhone, uma dica com Compartilhar → Adicionar à Tela de Início. Depois de "Agora não", volta em 14 dias, e o menu **Mais** tem "Instalar app" a qualquer momento. Código em `frontend/src/shared/pwa/`.
- Arquivos gerados (PDF da proposta): `frontend/src/shared/fileDelivery.tsx`. No Android e no computador, download comum; no iPhone, a folha de compartilhamento (Salvar em Arquivos, WhatsApp). O botão "Enviar" usa a Web Share API com arquivo.

## Arquitetura de pastas
- backend/app/core: configuração, banco, segurança
- backend/app/models: entidades do domínio
- backend/app/schemas: DTOs e validações
- backend/app/routes: endpoints por módulo
- backend/app/services: integrações externas e regras de negócio
- backend/app/reports: geração de PDF
- backend/app/seeds: seed inicial
- backend/alembic: migrations
- frontend/src: páginas, componentes, serviços e tipos

## Estratégia de evolução
1. MVP local com SQLite
2. CRUDs essenciais e dashboard
3. Relatórios PDF e importação/exportação Excel
4. Integrações ASAAS e Instagram
5. IA com base de conhecimento
6. Migração para PostgreSQL
