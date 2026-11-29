// The browser only talks to Next.js; these rewrites proxy to the backends (no CORS setup needed).
const AI = process.env.AI_URL || "http://localhost:8000";
const AUDIT = process.env.AUDIT_URL || "http://localhost:8081";

export default {
  async rewrites() {
    return [
      { source: "/api/ai/:path*", destination: `${AI}/:path*` },
      { source: "/api/audit/stats", destination: `${AUDIT}/api/audit/stats` },
      { source: "/api/audit", destination: `${AUDIT}/api/audit` },
    ];
  },
};
