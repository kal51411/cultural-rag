/**
 * Resolves the backend API base URL.
 * When NEXT_PUBLIC_API_URL is configured, directs traffic to external backend.
 * Otherwise, routes requests to self-contained Next.js Serverless API routes.
 */
export function getApiUrl(path: string): string {
  const cleanPath = path.startsWith('/') ? path : `/${path}`;
  if (process.env.NEXT_PUBLIC_API_URL) {
    return `${process.env.NEXT_PUBLIC_API_URL.replace(/\/$/, '')}${cleanPath}`;
  }
  return cleanPath;
}
