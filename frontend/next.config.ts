/** @type {import('next').NextConfig} */
const nextConfig = {
    images: {
      // Images are already optimized in R2 / at the source, so skip Vercel's
      // Image Optimization API (and its usage-based billing).
      unoptimized: true,
      remotePatterns: [
        {
          protocol: 'https',
          hostname: 'digitech-ecommerce.blr1.cdn.digitaloceanspaces.com',
          port: '',
          pathname: '/**',
        },
        {
          protocol: 'https',
          hostname: 'cdn.karakoreanbeauty.com',
          port: '',
          pathname: '/**',
        },
        {
          protocol: 'https',
          hostname: 'api.karakoreanbeauty.com',
          port: '',
          pathname: '/**',
        },
        {
          protocol: 'https',
          hostname: 'images.unsplash.com',
          port: '',
          pathname: '/**',
        },
        {
          protocol: 'http',
          hostname: 'localhost',
          port: '8000',
          pathname:'/**',
        }
      ],
    },
    // Optimize bundle size
    compress: true,
    // Enable SWR (stale-while-revalidate) for API responses
    experimental: {
      optimizePackageImports: ['lucide-react', '@radix-ui'],
    },
    async headers() {
      return [
        {
          source: '/images/banner/:path*',
          headers: [
            {
              key: 'Cache-Control',
              value: 'public, max-age=31536000, immutable',
            },
          ],
        },
        {
          source: '/images/:path*.(avif|webp|jpg|jpeg|png)',
          headers: [
            {
              key: 'Cache-Control',
              value: 'public, max-age=31536000, immutable',
            },
          ],
        },
      ];
    },
  };

export default nextConfig;
