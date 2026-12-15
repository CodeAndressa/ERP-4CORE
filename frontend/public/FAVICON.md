# Favicon e ícones do app 4Core

Gerados a partir de `logo-mark.png` (a marca sem o nome):

- `favicon.ico` (32x32) e `icons/favicon-64.png`: aba do navegador.
- `icons/apple-touch-icon-180.png`: ícone da Tela de Início do iPhone. Fundo cheio, sem transparência, porque o iOS pinta de preto o que é transparente.
- `icons/pwa-192.png` e `icons/pwa-512.png`: ícones do manifesto (Android, Chrome, Edge).
- `icons/pwa-maskable-192.png` e `icons/pwa-maskable-512.png`: versão "maskable", com a marca menor, para o Android recortar em círculo ou gota sem cortar o desenho.

Fundo: degradê `#2b165c` → `#120224` (índigo da marca até o roxo mais fundo). Para trocar a marca, gere de novo os seis arquivos com o mesmo nome e tamanho; o manifesto fica em `vite.config.ts`.

O Vite serve esta pasta na raiz do site automaticamente.
