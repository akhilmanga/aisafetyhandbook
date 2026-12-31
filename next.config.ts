import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  async redirects() {
    return [
      {
        source: "/AI_Safety_Handbook_V1_Jan2027.pdf",
        destination: "/AI_Safety_Handbook.pdf",
        permanent: true,
      },
      {
        source: "/AI_Safety_Handbook_V1_Jan2027_CN.pdf",
        destination: "/zh/AI_Safety_Handbook.pdf",
        permanent: true,
      },
    ];
  },
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
