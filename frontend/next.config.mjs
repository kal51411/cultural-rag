/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Only proxy to external Python backend if BACKEND_PROXY is explicitly enabled
  ...(process.env.BACKEND_PROXY === 'true'
    ? {
        async rewrites() {
          return [
            {
              source: '/api/:path*',
              destination: (process.env.BACKEND_URL || 'http://127.0.0.1:8000') + '/api/:path*',
            },
          ];
        },
      }
    : {}),
};

export default nextConfig;
