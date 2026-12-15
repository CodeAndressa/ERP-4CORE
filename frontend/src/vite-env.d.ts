/// <reference types="vite/client" />
/// <reference types="vite-plugin-pwa/react" />

declare interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_PUBLIC_URL: string;
}

declare interface ImportMeta {
  readonly env: ImportMetaEnv;
}
