/** @type {import('next').NextConfig} */
const nextConfig = {
    // Output for Vercel deployment
    output: 'standalone',

    // Image optimization
    images: {
        unoptimized: false,
        domains: [],
    },

    // Environment variables (will be set on Vercel)
    env: {
        NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
    },

    // Performance optimizations
    poweredByHeader: false,
    reactStrictMode: true,

    // Disable x-powered-by header
    headers: async () => {
        return [
            {
                source: '/(.*)',
                headers: [
                    {
                        key: 'X-Frame-Options',
                        value: 'DENY',
                    },
                    {
                        key: 'X-Content-Type-Options',
                        value: 'nosniff',
                    },
                    {
                        key: 'Referrer-Policy',
                        value: 'origin-when-cross-origin',
                    },
                ],
            },
        ];
    },
};

module.exports = nextConfig;
