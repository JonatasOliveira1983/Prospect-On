"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, Clock, Search } from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
import MonitoredEcosystemBanner from "../../components/MonitoredEcosystemBanner";
import { BlogVerticalBanner } from "../../components/BlogPromoBanners";
import { BlurText, ShinyText, SpotlightCard } from "../../components/ui/ReactBits";
import { api } from "../../lib/api";
import {
  BlogPostItem,
  DEFAULT_BLOG_POSTS,
  DR_LI_AUTHOR,
} from "../../lib/blogPosts";

const CATEGORIES = [
  { id: "", label: "Todos os artigos" },
  { id: "EVERGREEN", label: "Guias Práticos (Lei 14.133)" },
  { id: "OFICIAL_GOV", label: "Fontes Oficiais (Gov.br / TCU)" },
];

const KEYWORDS = [
  "Lei 14.133/2021",
  "Dispensa Eletrônica",
  "PNCP",
  "Art. 164",
  "Habilitação",
  "Certidões",
  "TCU e AGU",
  "Predição de Preços",
];

export default function BlogIndexPage() {
  const [category, setCategory] = useState<string>("");
  const [searchTerm, setSearchTerm] = useState<string>("");
  const [apiPosts, setApiPosts] = useState<BlogPostItem[]>([]);

  useEffect(() => {
    api
      .getBlogPosts("", 30)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (Array.isArray(d?.items) && d.items.length > 0) {
          setApiPosts(d.items);
        }
      })
      .catch(() => {});
  }, []);

  const posts = useMemo(() => {
    const bySlug = new Map<string, BlogPostItem>();
    for (const p of DEFAULT_BLOG_POSTS) {
      bySlug.set(p.slug, p);
    }
    for (const p of apiPosts) {
      const existing = bySlug.get(p.slug);
      bySlug.set(p.slug, {
        ...existing,
        ...p,
        image_url: p.image_url || existing?.image_url || "/blog/foto-dispensa.jpg",
        author_name: p.author_name || existing?.author_name || DR_LI_AUTHOR.name,
        author_avatar: p.author_avatar || existing?.author_avatar || DR_LI_AUTHOR.avatar,
      });
    }
    const q = searchTerm.trim().toLowerCase();
    return Array.from(bySlug.values()).filter((p) => {
      const matchCat = !category || p.category.toUpperCase() === category.toUpperCase();
      const matchQ =
        !q ||
        p.title.toLowerCase().includes(q) ||
        p.summary.toLowerCase().includes(q) ||
        p.tag_label.toLowerCase().includes(q);
      return matchCat && matchQ;
    });
  }, [apiPosts, category, searchTerm]);

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      <header className="border-b border-hairline bg-surface/90 backdrop-blur sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={28} />
          </Link>
          <nav className="hidden sm:flex items-center gap-6 text-xs font-medium text-ink-secondary">
            <Link href="/" className="hover:text-ink">
              Início
            </Link>
            <Link href="/blog" className="text-ink font-semibold">
              Blog
            </Link>
            <Link href="/boas-vindas" className="hover:text-ink">
              Teste grátis 15 dias
            </Link>
          </nav>
          <div className="flex items-center gap-2">
            <Link
              href="/login"
              className="h-9 px-3.5 rounded-lg border border-hairline bg-surface hover:bg-elevated text-xs font-medium text-ink inline-flex items-center"
            >
              Entrar
            </Link>
            <Link
              href="/boas-vindas"
              className="h-9 px-3.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-medium inline-flex items-center"
            >
              Testar 15 dias grátis
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-10 space-y-8">
        {/* Cabeçalho editorial limpo (sem banner promocional competindo no topo) */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-hairline pb-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-surface dark:bg-white/[0.04] border border-hairline text-xs font-medium">
              <BookOpen size={13} className="text-brand-ink" />
              <ShinyText text="Editorial GovTech · Assinado por Dr. Li" />
            </div>
            <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-ink">
              <BlurText text="Blog Prospect-On | Licitações e Lei 14.133" />
            </h1>
          </div>

          <div className="relative w-full md:w-72">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Buscar conteúdo..."
              className="w-full h-10 pl-9 pr-3 rounded-lg border border-hairline-strong bg-surface text-xs text-ink placeholder:text-ink-muted"
            />
          </div>
        </div>

        {/* Layout em 3 Colunas (estilo portal editorial) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Coluna Esquerda: Categorias */}
          <aside className="lg:col-span-3 space-y-4">
            <div className="rounded-xl border border-hairline bg-elevated p-4 space-y-2">
              <p className="text-xs font-semibold text-ink px-2 pb-1 border-b border-hairline">
                Categorias de conteúdo
              </p>
              <div className="flex flex-col gap-1">
                {CATEGORIES.map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setCategory(tab.id)}
                    className={`text-left px-3 py-2 rounded-lg text-xs font-medium transition-colors cursor-pointer ${
                      category === tab.id
                        ? "bg-brand text-white"
                        : "text-ink-secondary hover:bg-surface hover:text-ink"
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="rounded-xl border border-hairline bg-elevated p-4 flex items-center gap-3">
              <img
                src={DR_LI_AUTHOR.avatar}
                alt={DR_LI_AUTHOR.name}
                className="w-11 h-11 rounded-full object-cover border border-hairline shrink-0"
              />
              <div className="min-w-0">
                <p className="text-xs font-semibold text-ink truncate">{DR_LI_AUTHOR.name}</p>
                <p className="text-[11px] text-ink-muted line-clamp-2">
                  Especialista IA em editais e Lei nº 14.133/2021
                </p>
              </div>
            </div>
          </aside>

          {/* Coluna Central: Feed Horizontal de Artigos */}
          <section className="lg:col-span-6 space-y-5">
            {posts.length === 0 ? (
              <div className="rounded-xl border border-hairline bg-surface p-8 text-center text-xs text-ink-muted">
                Nenhum artigo encontrado para &ldquo;{searchTerm}&rdquo;.
              </div>
            ) : (
              posts.map((post) => (
                <SpotlightCard
                  key={post.id}
                  className="group rounded-xl border border-hairline bg-elevated overflow-hidden"
                >
                  <article className="grid grid-cols-1 sm:grid-cols-12">
                    <Link
                      href={`/blog/${post.slug}`}
                      className="sm:col-span-5 block bg-[#090B10] overflow-hidden min-h-[160px] relative"
                    >
                      <img
                        src={post.image_url || "/blog/foto-dispensa.jpg"}
                        alt={post.title}
                        className="w-full h-full object-cover group-hover:scale-[1.04] transition-transform duration-500"
                      />
                      <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/45 via-transparent to-transparent" />
                    </Link>
                    <div className="sm:col-span-7 p-4 sm:p-5 flex flex-col justify-between gap-3">
                      <div className="space-y-2">
                        <div className="flex items-center justify-between gap-2 text-[11px]">
                          <span className="font-medium text-brand-ink truncate">
                            {post.tag_label || post.category}
                          </span>
                          <span className="inline-flex items-center gap-1 text-ink-muted shrink-0">
                            <Clock size={11} />
                            {post.reading_minutes} min
                          </span>
                        </div>
                        <h2 className="text-base font-semibold text-ink leading-snug">
                          <Link
                            href={`/blog/${post.slug}`}
                            className="hover:text-brand-ink transition-colors"
                          >
                            {post.title}
                          </Link>
                        </h2>
                        <p className="text-xs text-ink-secondary line-clamp-2 leading-relaxed">
                          {post.summary}
                        </p>
                      </div>

                      <div className="flex items-center justify-between text-[11px] pt-2 border-t border-hairline">
                        <span className="text-ink-muted">
                          Por <strong className="text-ink">{post.author_name || DR_LI_AUTHOR.name}</strong>
                        </span>
                        <Link
                          href={`/blog/${post.slug}`}
                          className="font-medium text-brand-ink inline-flex items-center gap-1 hover:underline"
                        >
                          Ler mais <ArrowRight size={12} />
                        </Link>
                      </div>
                    </div>
                  </article>
                </SpotlightCard>
              ))
            )}
          </section>

          {/* Coluna Direita: Palavras-chave + Banner Vertical */}
          <aside className="lg:col-span-3 space-y-6">
            <div className="rounded-xl border border-hairline bg-elevated p-4 space-y-3">
              <p className="text-xs font-semibold text-ink">Palavras-chave</p>
              <div className="flex flex-wrap gap-1.5">
                {KEYWORDS.map((kw) => (
                  <button
                    key={kw}
                    type="button"
                    onClick={() => setSearchTerm(kw)}
                    className="px-2.5 py-1 rounded-md bg-surface border border-hairline text-[11px] text-ink-secondary hover:text-ink hover:border-brand/40 cursor-pointer"
                  >
                    {kw}
                  </button>
                ))}
              </div>
            </div>

            <BlogVerticalBanner />
          </aside>
        </div>

        {/* Vitrine Vetorial de Abrangência Nacional no Rodapé */}
        <MonitoredEcosystemBanner />
      </main>
    </div>
  );
}
