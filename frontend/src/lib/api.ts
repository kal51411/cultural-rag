/**
 * Resolves the backend API base URL.
 * In local client-side mode, points directly to http://127.0.0.1:8000
 * to avoid Next.js reverse-proxy socket reset timeouts during dual generation.
 */
export function getApiUrl(path: string): string {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  if (typeof window !== 'undefined') {
    const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    if (isLocal) {
      return `http://127.0.0.1:8000${cleanPath}`;
    }
  }
  return cleanPath;
}
