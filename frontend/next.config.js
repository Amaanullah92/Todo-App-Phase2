/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  compress: true,
  experimental: {
    turbo: {
      enabled: false // Disable Turbopack entirely
    }
  },
}

module.exports = nextConfig
