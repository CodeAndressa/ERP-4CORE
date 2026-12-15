import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';
export default defineConfig({
    plugins: [
        react(),
        // O ERP instalavel no celular. O service worker guarda so o "casco" do
        // app (HTML, JS, CSS, fontes e icones gerados no build): abre rapido e
        // continua abrindo com rede ruim. Os dados vem da API em outro dominio
        // (VITE_API_BASE_URL) e nao passam por nenhuma regra de cache daqui: sao
        // autenticados e mudam o tempo todo, entao vao sempre direto para a rede.
        VitePWA({
            // `prompt`, e nao `autoUpdate`: a versao nova espera a usuaria tocar em
            // "Atualizar". Recarregar sozinho no meio de um orcamento perderia o
            // que ela estava digitando.
            registerType: 'prompt',
            injectRegister: false,
            includeAssets: ['favicon.ico', 'icons/apple-touch-icon-180.png'],
            manifest: {
                id: '/',
                name: 'ERP 4Core',
                short_name: '4Core',
                description: 'Comercial, financeiro e marketing da 4Core no celular.',
                lang: 'pt-BR',
                dir: 'ltr',
                start_url: '/dashboard',
                scope: '/',
                display: 'standalone',
                orientation: 'portrait',
                theme_color: '#2b165c',
                background_color: '#120224',
                categories: ['business', 'productivity'],
                icons: [
                    { src: '/icons/pwa-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
                    { src: '/icons/pwa-512.png', sizes: '512x512', type: 'image/png', purpose: 'any' },
                    { src: '/icons/pwa-maskable-192.png', sizes: '192x192', type: 'image/png', purpose: 'maskable' },
                    { src: '/icons/pwa-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
                ],
                // Atalhos do toque longo no icone (Android): as telas do dia a dia.
                shortcuts: [
                    { name: 'Novo orçamento', short_name: 'Orçamento', url: '/comercial/orcamento', icons: [{ src: '/icons/pwa-192.png', sizes: '192x192' }] },
                    { name: 'Leads', url: '/comercial/leads', icons: [{ src: '/icons/pwa-192.png', sizes: '192x192' }] },
                    { name: 'Follow-up', url: '/comercial/followup', icons: [{ src: '/icons/pwa-192.png', sizes: '192x192' }] },
                    { name: 'Financeiro', url: '/financeiro', icons: [{ src: '/icons/pwa-192.png', sizes: '192x192' }] },
                ],
            },
            workbox: {
                // O logo de 3000 px e a foto do relogio ficam fora: entram so quando
                // alguma tela pede, como qualquer imagem.
                globPatterns: ['**/*.{js,css,html,woff2,ico}', 'icons/*.png', 'documentos/*.{jpg,png}', 'logo-mark.png'],
                globIgnores: ['**/Logo com Tipografia*'],
                maximumFileSizeToCacheInBytes: 4 * 1024 * 1024,
                // Qualquer rota do app abre o index.html guardado, inclusive offline.
                navigateFallback: '/index.html',
                navigateFallbackDenylist: [/^\/api\//, /\/[^/?]+\.[^/]+$/],
                cleanupOutdatedCaches: true,
                // Nenhuma `runtimeCaching`: de proposito. Requisicao que nao e do
                // casco (API, Meta, imagens remotas) segue para a rede sem cache.
            },
        }),
    ],
    envDir: '../',
    server: {
        port: 5174,
    },
});
