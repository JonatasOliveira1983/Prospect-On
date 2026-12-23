/**
 * Resolve o endpoint do backend FastAPI de forma segura:
 * - Em produção (prospect-on.com / workers.dev), usa sempre https://prospect-on.onrender.com
 *   mesmo que NEXT_PUBLIC_API_URL não tenha sido injetada em build-time na Cloudflare.
 * - Em desenvolvimento local (localhost / 127.0.0.1), usa http://localhost:8002.
 */
const DEFAULT_PROD_BACKEND = 'https://prospect-on.onrender.com';

function resolveBackendUrl(): string {
  let raw = (process.env.NEXT_PUBLIC_API_URL || '').trim();
  if (!raw) {
    if (typeof window !== 'undefined') {
      const host = window.location.hostname;
      raw = host === 'localhost' || host === '127.0.0.1'
        ? 'http://localhost:8002'
        : DEFAULT_PROD_BACKEND;
    } else {
      raw = (process.env.BACKEND_URL || DEFAULT_PROD_BACKEND).trim();
    }
  }
  if (raw && !raw.startsWith('http://') && !raw.startsWith('https://') && !raw.startsWith('//')) {
    raw = `https://${raw}`;
  }
  return raw.replace(/\/$/, '');
}

export const BACKEND = resolveBackendUrl();

function getUserIdHeader(): { [key: string]: string } {
  const headers: { [key: string]: string } = {};
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("authToken");
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    const userJson = localStorage.getItem("currentUser");
    if (userJson) {
      try {
        const user = JSON.parse(userJson);
        if (user && user.id) {
          headers["X-User-Id"] = user.id.toString();
        }
      } catch (e) {
        console.error("Erro ao ler currentUser para header", e);
      }
    }
  }
  return headers;
}

export const api = {
  leads:        () => fetch(`${BACKEND}/api/leads`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  scanStart:    (query: string, city: string, target: number, publicoAlvo?: string, palavraChave?: string, pilares?: string) => {
    let url = `${BACKEND}/api/scan/start?query=${encodeURIComponent(query)}&city=${encodeURIComponent(city)}&target=${target}`;
    if (publicoAlvo) url += `&publico_alvo=${encodeURIComponent(publicoAlvo)}`;
    if (palavraChave) url += `&palavra_chave=${encodeURIComponent(palavraChave)}`;
    if (pilares) url += `&pilares=${encodeURIComponent(pilares)}`;
    return fetch(url, { method: 'POST' });
  },
  sendToCRM:    (id: string) =>
    fetch(`${BACKEND}/api/leads/${id}/crm`, { method: 'POST', headers: { ...getUserIdHeader() } }),
  leadsClear:   () => fetch(`${BACKEND}/api/leads/clear`, { method: 'POST' }),
  usage:        () => fetch(`${BACKEND}/api/usage`, { cache: 'no-store' }),
  health:       () => fetch(`${BACKEND}/api/system/health`, { cache: 'no-store' }),
  ping:         () => fetch(`${BACKEND}/api/health`, { cache: 'no-store' }),
  analyzeLead:  (body: unknown) =>
    fetch(`${BACKEND}/api/analyze-lead`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }),
  favorite:     (id: string, is_favorite: boolean) =>
    fetch(`${BACKEND}/api/leads/${id}/favorite`, { method: 'POST', headers: { 'Content-Type': 'application/json', ...getUserIdHeader() }, body: JSON.stringify({ is_favorite }) }),
  interaction:  (id: string, body: unknown) =>
    fetch(`${BACKEND}/api/leads/${id}/interaction`, { method: 'POST', headers: { 'Content-Type': 'application/json', ...getUserIdHeader() }, body: JSON.stringify(body) }),
  leadBySlug:   (slug: string) => fetch(`${BACKEND}/api/leads/by-slug/${slug}`, { cache: 'no-store' }),
  status:       () => fetch(`${BACKEND}/api/system/health`, { cache: 'no-store' }),
  importLeads:  (leads: unknown[]) =>
    fetch(`${BACKEND}/api/leads/import`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ leads }) }),
  scanPillars:  (city: string = "São Paulo", pilares: string = "A,B,C") =>
    fetch(`${BACKEND}/api/scan-pillars?city=${encodeURIComponent(city)}&pilares=${encodeURIComponent(pilares)}`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  searchHistory: () =>
    fetch(`${BACKEND}/api/search-history`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  apifyImport: (city: string = "Sao Paulo, SP, Brasil", categories: string = "all") =>
    fetch(`${BACKEND}/api/apify/import?city=${encodeURIComponent(city)}&categories=${encodeURIComponent(categories)}`, { method: 'POST', headers: { ...getUserIdHeader() } }),
  apifyStats: () =>
    fetch(`${BACKEND}/api/apify/stats`, { cache: 'no-store' }),
  deleteSearchHistory: (entryId: number) =>
    fetch(`${BACKEND}/api/search-history/${entryId}`, { method: 'DELETE', headers: { ...getUserIdHeader() } }),
  deleteLead: (leadId: string) =>
    fetch(`${BACKEND}/api/leads/${leadId}`, { method: 'DELETE', headers: { ...getUserIdHeader() } }),
  leadsQuentes: (userId?: string | number) => {
    const url = userId 
      ? `${BACKEND}/api/admin/users/${userId}/leads-quentes` 
      : `${BACKEND}/api/leads-quentes`;
    return fetch(url, { cache: 'no-store', headers: { ...getUserIdHeader() } });
  },
  getConfiguracoes: () => fetch(`${BACKEND}/api/configuracoes`, { cache: 'no-store' }),
  saveConfiguracoes: (config: { limite_leads: number, cidade_base: string, pilar_varredura: string }) =>
    fetch(`${BACKEND}/api/configuracoes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config)
    }),
  hotLeadsScan: (city: string, limit?: number) =>
    fetch(`${BACKEND}/api/scan/hot-leads`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ city, limit })
    }),
  pinLead: (leadId: string, isPinned: boolean) =>
    fetch(`${BACKEND}/api/leads/${leadId}/pin`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ is_pinned: isPinned })
    }),
  clearPilarALeads: () =>
    fetch(`${BACKEND}/api/leads/clear-pilar-a`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() }
    }),
  assignLead: (leadId: string, userId: number) =>
    fetch(`${BACKEND}/api/leads/${leadId}/assign`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ user_id: userId })
    }),
  adminUsers: () =>
    fetch(`${BACKEND}/api/admin/users`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  register: (body: {
    email: string;
    password: string;
    name: string;
    phone?: string;
    document?: string;
    voucher_code?: string;
    selected_tools?: string[];
    auto_trial_15d?: boolean;
    lgpd_accepted?: boolean;
  }) =>
    fetch(`${BACKEND}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  getTrialEvolution: () =>
    fetch(`${BACKEND}/api/user/trial-evolution`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  getPainelSummary: (force: boolean = false) =>
    fetch(`${BACKEND}/api/user/painel-summary${force ? '?force=true' : ''}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  addTrialMemory: (body: { memory_type?: string; title: string; summary?: string; metadata?: Record<string, unknown> }) =>
    fetch(`${BACKEND}/api/user/trial-memories`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  lgpdExport: () =>
    fetch(`${BACKEND}/api/user/lgpd-export`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  lgpdDelete: () =>
    fetch(`${BACKEND}/api/user/lgpd-delete`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  getPersonalization: () =>
    fetch(`${BACKEND}/api/user/personalization`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  savePersonalization: (body: unknown) =>
    fetch(`${BACKEND}/api/user/personalization`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  biddingSearch: (body: {
    keyword?: string;
    niche?: string;
    uf?: string;
    city?: string;
    date_from?: string;
    date_to?: string;
    modality?: string;
    page?: number;
    page_size?: number;
  }) =>
    fetch(`${BACKEND}/api/bidding/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  biddingHistory: () =>
    fetch(`${BACKEND}/api/bidding/history`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  biddingDossier: (opportunity: unknown, save_to_sheet: boolean = true) =>
    fetch(`${BACKEND}/api/bidding/dossier`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ opportunity, save_to_sheet }),
    }),
  biddingSaved: () =>
    fetch(`${BACKEND}/api/bidding/saved`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  biddingSave: (opportunity: unknown) =>
    fetch(`${BACKEND}/api/bidding/saved`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(opportunity),
    }),
  biddingSaveBatch: (opportunities: unknown[], list_label: string = "") =>
    fetch(`${BACKEND}/api/bidding/saved/batch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ opportunities, list_label }),
    }),
  biddingChat: (body: {
    message: string;
    history?: unknown[];
    pending_filters?: unknown;
    confirmed?: boolean;
    mode?: string;
    page?: number;
    active_results?: unknown[];
    session_id?: string;
  }) =>
    fetch(`${BACKEND}/api/bidding/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  biddingChatStream: (
    body: {
      message: string;
      history?: unknown[];
      pending_filters?: unknown;
      confirmed?: boolean;
      mode?: string;
      page?: number;
      active_results?: unknown[];
      session_id?: string;
    },
    signal?: AbortSignal
  ) =>
    fetch(`${BACKEND}/api/bidding/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'text/event-stream',
        ...getUserIdHeader(),
      },
      body: JSON.stringify(body),
      signal,
    }),
  biddingChatSessions: () =>
    fetch(`${BACKEND}/api/bidding/chat/sessions`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  biddingDeleteChatSession: (sessionId: string) =>
    fetch(`${BACKEND}/api/bidding/chat/sessions/${encodeURIComponent(sessionId)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  biddingChatHistory: (sessionId: string = '') =>
    fetch(
      `${BACKEND}/api/bidding/chat/history${sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : ''}`,
      {
        cache: 'no-store',
        headers: { ...getUserIdHeader() },
      }
    ),
  biddingChatClear: () =>
    fetch(`${BACKEND}/api/bidding/chat/history`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  biddingDeleteSaved: (pncpId: string) =>
    fetch(`${BACKEND}/api/bidding/saved?pncp_id=${encodeURIComponent(pncpId)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  biddingDeleteSavedBatch: (pncpIds: string[]) =>
    fetch(`${BACKEND}/api/bidding/saved/delete-batch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ pncp_ids: pncpIds }),
    }),
  biddingAskEdital: (opportunity: unknown, question: string, pdfUrl: string = "") =>
    fetch(`${BACKEND}/api/bidding/ask-edital`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ opportunity, question, pdf_url: pdfUrl }),
    }),
  biddingPetitions: (opportunity: unknown, petition_type: string, contested_point: string, legal_basis: string = "") =>
    fetch(`${BACKEND}/api/bidding/petitions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ opportunity, petition_type, contested_point, legal_basis }),
    }),
  biddingUpdateStage: (pncpId: string, body: { pipeline_stage: string; bid_value?: number; outcome_notes?: string; notes?: string }) =>
    fetch(`${BACKEND}/api/bidding/saved/stage`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ pncp_id: pncpId, ...body }),
    }),
  biddingMyHistory: () =>
    fetch(`${BACKEND}/api/bidding/my-history`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  biddingDigestRun: (body?: { niche?: string; uf?: string; days?: number }) =>
    fetch(`${BACKEND}/api/bidding/digest/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body || {}),
    }),
  lookupCompanyCnpj: (cnpj: string) =>
    fetch(`${BACKEND}/api/user/companies/lookup-cnpj/${encodeURIComponent(cnpj)}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  getUserCompanies: () =>
    fetch(`${BACKEND}/api/user/companies`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  saveUserCompany: (company: unknown) =>
    fetch(`${BACKEND}/api/user/companies`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(company),
    }),
  setDefaultUserCompany: (companyId: string) =>
    fetch(`${BACKEND}/api/user/companies/${encodeURIComponent(companyId)}/default`, {
      method: 'PUT',
      headers: { ...getUserIdHeader() },
    }),
  clearDefaultUserCompanies: () =>
    fetch(`${BACKEND}/api/user/companies/deactivate`, {
      method: 'POST',
      headers: { ...getUserIdHeader() },
    }),
  getCompanyReadinessReport: (companyId: string) =>
    fetch(`${BACKEND}/api/user/companies/${encodeURIComponent(companyId)}/readiness-report`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  deleteUserCompany: (companyId: string) =>
    fetch(`${BACKEND}/api/user/companies/${encodeURIComponent(companyId)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  getUserDocuments: (companyId: string = "") =>
    fetch(`${BACKEND}/api/user/documents${companyId ? `?company_id=${encodeURIComponent(companyId)}` : ''}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  saveUserDocument: (doc: unknown) =>
    fetch(`${BACKEND}/api/user/documents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(doc),
    }),
  uploadUserDocument: (formData: FormData) =>
    fetch(`${BACKEND}/api/user/documents/upload`, {
      method: 'POST',
      headers: { ...getUserIdHeader() },
      body: formData,
    }),
  getUserDocumentFileUrl: (docId: string) =>
    `${BACKEND}/api/user/documents/${encodeURIComponent(docId)}/file`,
  fetchUserDocumentFile: (docId: string) =>
    fetch(`${BACKEND}/api/user/documents/${encodeURIComponent(docId)}/file`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  deleteUserDocument: (docId: string) =>
    fetch(`${BACKEND}/api/user/documents/${encodeURIComponent(docId)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  biddingPriceBenchmark: (keyword: string, uf: string = "BRASIL", estimated_value: number = 0) =>
    fetch(`${BACKEND}/api/bidding/price-benchmark`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ keyword, uf, estimated_value }),
    }),
  biddingMarketCompetitors: (keyword: string = "", uf: string = "BRASIL", days_ahead: number = 90) =>
    fetch(`${BACKEND}/api/bidding/market/competitors?keyword=${encodeURIComponent(keyword)}&uf=${encodeURIComponent(uf)}&days_ahead=${days_ahead}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  biddingCatalogSearch: (q: string, catalogType: string = "ALL") =>
    fetch(`${BACKEND}/api/bidding/catalog/search?q=${encodeURIComponent(q)}&catalog_type=${encodeURIComponent(catalogType)}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  biddingMonitorStart: (body: { pncp_id: string; orgao?: string; edital_number?: string; portal?: string }) =>
    fetch(`${BACKEND}/api/bidding/monitor/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  biddingMonitorPushEvent: (body: { pncp_id: string; sender?: string; message: string; is_urgent?: boolean }) =>
    fetch(`${BACKEND}/api/bidding/monitor/event`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  biddingMonitorEvents: (pncpId?: string) =>
    fetch(`${BACKEND}/api/bidding/monitor/events${pncpId ? `?pncp_id=${encodeURIComponent(pncpId)}` : ''}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  biddingDisputeSimulate: (body: {
    estimated_value: number;
    min_margin_pct?: number;
    current_best_bid?: number;
    decrement_pct?: number;
    decrement_fixed?: number;
    cost_floor?: number;
    mode?: string;
  }) =>
    fetch(`${BACKEND}/api/bidding/dispute/simulate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  adminOverview: (force: boolean = false) =>
    fetch(`${BACKEND}/api/admin/overview${force ? '?force=true' : ''}`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  adminInfraTelemetry: (force: boolean = false) =>
    fetch(`${BACKEND}/api/admin/infra-telemetry${force ? '?force=true' : ''}`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  adminArchitectureMemory: (force: boolean = false) =>
    fetch(`${BACKEND}/api/admin/architecture-memory${force ? '?force=true' : ''}`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  adminResetPassword: (userId: number, password: string, send_email: boolean = false) =>
    fetch(`${BACKEND}/api/admin/users/${userId}/password`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify({ password, send_email }),
    }),
  forgotPassword: (email: string) =>
    fetch(`${BACKEND}/api/auth/forgot-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    }),
  resetPassword: (email: string, code: string, new_password: string) =>
    fetch(`${BACKEND}/api/auth/reset-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, code, new_password }),
    }),
  adminUpdateUserAccess: (
    userId: number,
    body: { plan_tier?: string; extend_days?: number; blocked?: boolean }
  ) =>
    fetch(`${BACKEND}/api/admin/users/${userId}/access`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  adminGetUserActivity: (userId: number) =>
    fetch(`${BACKEND}/api/admin/users/${userId}/activity`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminGetUserTrialEvolution: (userId: number) =>
    fetch(`${BACKEND}/api/admin/users/${userId}/trial-evolution`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminDeleteUser: (userId: number) =>
    fetch(`${BACKEND}/api/admin/users/${userId}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  getBlogPosts: (category: string = '', limit: number = 30) => {
    const q = new URLSearchParams();
    if (category) q.set('category', category);
    if (limit) q.set('limit', String(limit));
    return fetch(`${BACKEND}/api/blog/posts?${q.toString()}`, { cache: 'no-store' });
  },
  getBlogPost: (slug: string) =>
    fetch(`${BACKEND}/api/blog/posts/${encodeURIComponent(slug)}`, { cache: 'no-store' }),
  adminGenerateBlogPost: (body: {
    topic: string;
    category?: string;
    source_name?: string;
    source_url?: string;
    notes?: string;
  }) =>
    fetch(`${BACKEND}/api/admin/blog/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  validateVoucher: (code: string) =>
    fetch(`${BACKEND}/api/vouchers/validate/${encodeURIComponent(code)}`, {
      cache: 'no-store',
    }),
  adminGetVouchers: () =>
    fetch(`${BACKEND}/api/admin/vouchers`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminCreateVoucher: (body: {
    code: string;
    recipient_name?: string;
    days_valid?: number;
    max_uses?: number;
    promo_copy?: string;
  }) =>
    fetch(`${BACKEND}/api/admin/vouchers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  adminToggleVoucher: (code: string) =>
    fetch(`${BACKEND}/api/admin/vouchers/${encodeURIComponent(code)}/toggle`, {
      method: 'PUT',
      headers: { ...getUserIdHeader() },
    }),
  adminDeleteVoucher: (code: string) =>
    fetch(`${BACKEND}/api/admin/vouchers/${encodeURIComponent(code)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),

  // Billing / Checkout Asaas
  createAsaasCheckout: (payload: {
    plan_id: string;
    cycle: "MONTHLY" | "YEARLY";
    billing_type: "PIX" | "CREDIT_CARD" | "BOLETO" | "UNDEFINED";
    name: string;
    email: string;
    cpf_cnpj: string;
    phone?: string;
    password?: string;
  }) =>
    fetch(`${BACKEND}/api/billing/checkout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getAsaasPaymentStatus: (paymentId: string) =>
    fetch(`${BACKEND}/api/billing/payment-status/${encodeURIComponent(paymentId)}`, {
      cache: 'no-store',
    }),

  // Funil de E-mails Admin (Resend)
  getAdminEmailFunnel: () =>
    fetch(`${BACKEND}/api/admin/email-funnel`, { cache: 'no-store', headers: { ...getUserIdHeader() } }),
  sendAdminFunnelTest: (payload: {
    step_id: string;
    to_email: string;
    recipient_name?: string;
    subject?: string;
    body_text?: string;
    resend_api_key?: string;
  }) =>
    fetch(`${BACKEND}/api/admin/email-funnel/send-test`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  runAdminFunnelStep: (payload: {
    step_id: string;
    subject?: string;
    body_text?: string;
    target_emails?: string[];
    resend_api_key?: string;
  }) =>
    fetch(`${BACKEND}/api/admin/email-funnel/run-step`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),

  // Base Legal Verificada (Planalto + ctresb/leis) & Reforma Tributária (LC 214/2025) & Panorama Nacional
  biddingNationalHeatmap: (force: boolean = false) =>
    fetch(`${BACKEND}/api/bidding/national-heatmap${force ? '?force=true' : ''}`, { cache: 'no-store' }),
  biddingRadarSources: () =>
    fetch(`${BACKEND}/api/bidding/radar-sources`, { cache: 'no-store' }),
  getLegalNorms: () =>
    fetch(`${BACKEND}/api/legal/norms`, { cache: 'no-store' }),
  searchLegalArticles: (q: string = '', norm: string = '', limit: number = 12) => {
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (norm) params.set('norm', norm);
    params.set('limit', String(limit));
    return fetch(`${BACKEND}/api/legal/search?${params.toString()}`, { cache: 'no-store' });
  },
  getDrLiQuota: () =>
    fetch(`${BACKEND}/api/dr-li/quota`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  getRtcReference: () =>
    fetch(`${BACKEND}/api/tax/rtc/reference`, { cache: 'no-store' }),
  simulateRtcTax: (payload: {
    valor_operacao: number;
    uf_destino: string;
    ano: number;
    regime_atual: string;
    tipo_operacao: string;
    classificacao_rtc: string;
    creditos_insumos_pct: number;
    imposto_seletivo_pct?: number;
    custo_direto?: number;
    margem_desejada_pct: number;
    count_quota?: boolean;
    origem_label?: string;
  }) =>
    fetch(`${BACKEND}/api/tax/rtc/simulate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  generateDrLiCheckupReport: (payload: {
    report_mode: 'CHECKUP_PRE_PREGAO' | 'REEQUILIBRIO_ART124';
    origem_tipo?: string;
    origem_label?: string;
    orgao_contratante?: string;
    numero_contrato?: string;
    objeto_contrato?: string;
    empresa_nome?: string;
    empresa_cnpj?: string;
    valor_operacao: number;
    custo_direto?: number;
    uf_destino: string;
    ano: number;
    regime_atual: string;
    tipo_operacao: string;
    classificacao_rtc: string;
    creditos_insumos_pct: number;
    margem_desejada_pct: number;
    observacoes?: string;
  }) =>
    fetch(`${BACKEND}/api/dr-li/checkup-report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  generateDrLiLegalPlaybookReport: (payload: {
    playbook_id: string;
    orgao_contratante?: string;
    numero_edital?: string;
    objeto?: string;
    empresa_nome?: string;
    empresa_cnpj?: string;
    ponto_contestado?: string;
    article_norm?: string;
    article_num?: string;
  }) =>
    fetch(`${BACKEND}/api/dr-li/legal-playbook-report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  generateReequilibrio: (payload: {
    orgao_contratante: string;
    numero_contrato: string;
    objeto_contrato: string;
    empresa_nome?: string;
    empresa_cnpj?: string;
    valor_contrato: number;
    uf_destino: string;
    ano_impacto: number;
    regime_atual: string;
    tipo_operacao: string;
    classificacao_rtc: string;
    creditos_insumos_pct: number;
    margem_desejada_pct: number;
    observacoes?: string;
  }) =>
    fetch(`${BACKEND}/api/dr-li/reequilibrio`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  getSicafDiagnostic: (companyId?: number) => {
    const qs = companyId ? `?company_id=${companyId}` : '';
    return fetch(`${BACKEND}/api/sicaf/diagnostic${qs}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    });
  },
  getSicafPartnerConfig: () =>
    fetch(`${BACKEND}/api/sicaf/partner-config`, { cache: 'no-store' }),
  updateSicafPartnerConfig: (payload: {
    partner_name?: string;
    partner_code?: string;
    ecpf_url?: string;
    ecnpj_url?: string;
    cloud_cert_url?: string;
    assessoria_url?: string;
    assessoria_price?: string;
    assessoria_label?: string;
  }) =>
    fetch(`${BACKEND}/api/admin/sicaf-partner-config`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  getAssessoriaPackages: () =>
    fetch(`${BACKEND}/api/assessoria/packages`, { cache: 'no-store' }),
  createAssessoriaCheckout: (payload: {
    package_id: string;
    billing_type: 'PIX' | 'CREDIT_CARD' | 'BOLETO' | 'UNDEFINED';
    name: string;
    email: string;
    cpf_cnpj: string;
    phone?: string;
    company_name?: string;
  }) =>
    fetch(`${BACKEND}/api/assessoria/checkout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(payload),
    }),
  adminSystemHealth: (force: boolean = false) =>
    fetch(`${BACKEND}/api/admin/system-health${force ? '?force=true' : ''}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminSearchCanary: (force: boolean = true) =>
    fetch(`${BACKEND}/api/admin/search-canary${force ? '?force=true' : ''}`, {
      method: 'POST',
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminListPresentations: () =>
    fetch(`${BACKEND}/api/admin/presentations`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminGetPresentation: (id: string) =>
    fetch(`${BACKEND}/api/admin/presentations/${encodeURIComponent(id)}`, {
      cache: 'no-store',
      headers: { ...getUserIdHeader() },
    }),
  adminCreatePresentation: (body: {
    title: string;
    description?: string;
    template?: 'orbital' | 'globe' | 'journey' | 'freeform';
    theme?: 'white' | 'editorial' | 'dark' | 'custom';
    custom_bg?: string;
    show_logo?: boolean;
    slides?: unknown[];
  }) =>
    fetch(`${BACKEND}/api/admin/presentations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  adminUpdatePresentation: (id: string, body: Record<string, unknown>) =>
    fetch(`${BACKEND}/api/admin/presentations/${encodeURIComponent(id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getUserIdHeader() },
      body: JSON.stringify(body),
    }),
  adminDuplicatePresentation: (id: string) =>
    fetch(`${BACKEND}/api/admin/presentations/${encodeURIComponent(id)}/duplicate`, {
      method: 'POST',
      headers: { ...getUserIdHeader() },
    }),
  adminDeletePresentation: (id: string) =>
    fetch(`${BACKEND}/api/admin/presentations/${encodeURIComponent(id)}`, {
      method: 'DELETE',
      headers: { ...getUserIdHeader() },
    }),
  adminUploadPresentationAsset: (id: string, formData: FormData) =>
    fetch(`${BACKEND}/api/admin/presentations/${encodeURIComponent(id)}/assets`, {
      method: 'POST',
      headers: { ...getUserIdHeader() },
      body: formData,
    }),
};

export const WS_URL = BACKEND
  .replace(/^https:\/\//, 'wss://')
  .replace(/^http:\/\//, 'ws://');

export function resolveLeadImageUrl(url?: string) {
  if (!url) {
    // Retorna uma foto moderna e premium de fachada de edifício do Unsplash como placeholder
    return "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=600&auto=format&fit=crop&q=80";
  }
  
  // Tratar URLs relativas
  if (url.startsWith('/')) {
    return `${BACKEND}${url}`;
  }
  
  // Tratar gravação legada de localhost:8002 no banco de dados quando em produção
  if (url.includes('localhost:8002') && !BACKEND.includes('localhost:8002')) {
    return url.replace(/http:\/\/localhost:8002/, BACKEND);
  }
  
  return url;
}
