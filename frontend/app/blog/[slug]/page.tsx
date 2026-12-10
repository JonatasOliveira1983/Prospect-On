"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  ExternalLink,
  ListOrdered,
} from "lucide-react";
import ProspectLogo from "../../../components/ProspectLogo";
import { ReformaMcpSpotlightBanner } from "../../../components/DashboardBanners";
import {
  BlogHorizontalBanner,
  BlogVerticalBanner,
} from "../../../components/BlogPromoBanners";
import { api } from "../../../lib/api";
import {
  BlogPostItem,
  DEFAULT_BLOG_POSTS,
  DR_LI_AUTHOR,
} from "../../../lib/blogPosts";

function slugifyHeading(text: string) {
  return text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9\s-]/g, "")
    .trim()
    .replace(/\s+/g, "-");
}

function extractHeadings(md: string) {
  const headings: { id: string; text: string; level: 2 | 3 }[] = [];
  for (const raw of (md || "").split("\n")) {
    const line = raw.trim();
    if (line.startsWith("## ")) {
      const text = line.replace(/^##\s+/, "");
      headings.push({ id: slugifyHeading(text), text, level: 2 });
    } else if (line.startsWith("### ")) {
      const text = line.replace(/^###\s+/, "");
      headings.push({ id: slugifyHeading(text), text, level: 3 });
    }
  }
  return headings;
}

export default function BlogArticlePage() {
  const params = useParams();
  const slug = String(params?.slug || "");
  const fallbackPost = DEFAULT_BLOG_POSTS.find((p) => p.slug === slug) || null;
  const [post, setPost] = useState<BlogPostItem | null>(fallbackPost);

  useEffect(() => {
    if (!slug) return;
    api
      .getBlogPost(slug)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.slug) {
          setPost({
            ...fallbackPost,
            ...d,
            image_url: d.image_url || fallbackPost?.image_url || "/blog/foto-dispensa.jpg",
            inline_images: d.inline_images || fallbackPost?.inline_images,
            summary_bullets: d.summary_bullets || fallbackPost?.summary_bullets,
            faq: d.faq || fallbackPost?.faq,
            sources: d.sources || fallbackPost?.sources,
            author_name: d.author_name || fallbackPost?.author_name || DR_LI_AUTHOR.name,
            author_role: d.author_role || fallbackPost?.author_role || DR_LI_AUTHOR.role,
            author_avatar: d.author_avatar || fallbackPost?.author_avatar || DR_LI_AUTHOR.avatar,
          });
        }
      })
      .catch(() => {});
  }, [slug, fallbackPost]);

  const headings = useMemo(
    () => extractHeadings(post?.content_md || ""),
    [post?.content_md]
  );

  const relatedPosts = useMemo(
    () => DEFAULT_BLOG_POSTS.filter((p) => p.slug !== slug).slice(0, 2),
    [slug]
  );

  const renderArticleBody = (md: string, inlineImgs: { url: string; caption: string }[] = []) => {
    const lines = (md || "").split("\n");
    let h2Count = 0;
    const nodes: React.ReactNode[] = [];

    lines.forEach((raw, idx) => {
      const line = raw.trim();
      if (!line) {
        nodes.push(<div key={`sp-${idx}`} className="h-2" />);
        return;
      }
      if (line.startsWith("## ")) {
        const text = line.replace(/^##\s+/, "");
        const id = slugifyHeading(text);
        // Intercala imagem editorial após a 2ª e a 4ª seção H2
        if (h2Count === 1 && inlineImgs[0]) {
          nodes.push(
            <figure key={`img-0-${idx}`} className="my-6 rounded-xl overflow-hidden border border-hairline bg-surface">
              <img src={inlineImgs[0].url} alt={inlineImgs[0].caption} className="w-full aspect-video object-cover" />
              <figcaption className="px-4 py-2.5 text-[11px] text-ink-muted border-t border-hairline">
                {inlineImgs[0].caption}
              </figcaption>
            </figure>
          );
        }
        if (h2Count === 3 && inlineImgs[1]) {
          nodes.push(
            <figure key={`img-1-${idx}`} className="my-6 rounded-xl overflow-hidden border border-hairline bg-surface">
              <img src={inlineImgs[1].url} alt={inlineImgs[1].caption} className="w-full aspect-video object-cover" />
              <figcaption className="px-4 py-2.5 text-[11px] text-ink-muted border-t border-hairline">
                {inlineImgs[1].caption}
              </figcaption>
            </figure>
          );
        }
        h2Count += 1;
        nodes.push(
          <h2 id={id} key={`h2-${idx}`} className="text-xl sm:text-2xl font-semibold text-ink pt-5 scroll-mt-24">
            {text}
          </h2>
        );
        return;
      }
      if (line.startsWith("### ")) {
        const text = line.replace(/^###\s+/, "");
        const id = slugifyHeading(text);
        nodes.push(
          <h3 id={id} key={`h3-${idx}`} className="text-base sm:text-lg font-semibold text-ink pt-3 scroll-mt-24">
            {text}
          </h3>
        );
        return;
      }
      if (line.startsWith("- ") || /^\d+\.\s/.test(line)) {
        const cleaned = line.replace(/^(-\s+|\d+\.\s+)/, "").replace(/\*\*/g, "");
        nodes.push(
          <li key={`li-${idx}`} className="ml-5 list-disc text-sm text-ink-secondary leading-relaxed">
            {cleaned}
          </li>
        );
        return;
      }
      nodes.push(
        <p key={`p-${idx}`} className="text-sm text-ink-secondary leading-relaxed">
          {line.replace(/\*\*/g, "")}
        </p>
      );
    });

    return nodes;
  };

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      <header className="border-b border-hairline bg-surface/90 backdrop-blur sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center">
            <ProspectLogo height={28} />
          </Link>
          <div className="flex items-center gap-2">
            <Link
              href="/blog"
              className="h-9 px-3 rounded-lg border border-hairline bg-surface hover:bg-elevated text-xs font-medium text-ink inline-flex items-center"
            >
              Blog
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

      {!post ? (
        <main className="flex-1 max-w-3xl w-full mx-auto px-4 sm:px-6 py-16">
          <div className="rounded-xl border border-hairline bg-surface p-8 text-center space-y-3">
            <p className="text-sm text-ink-muted">Artigo não encontrado.</p>
            <Link href="/blog" className="text-xs text-brand-ink hover:underline">
              Ver todos os artigos
            </Link>
          </div>
        </main>
      ) : (
        <>
          {/* Capa ampla com card sobreposto (estilo portal jurídico) */}
          <div className="relative w-full bg-[#0F172A]">
            <div className="h-56 sm:h-72 w-full overflow-hidden opacity-45">
              <img
                src={post.image_url || "/blog/foto-dispensa.jpg"}
                alt={post.title}
                className="w-full h-full object-cover"
              />
            </div>
            <div className="max-w-5xl mx-auto px-4 sm:px-6 -mt-24 sm:-mt-28 relative z-10">
              <div className="rounded-2xl border border-hairline bg-elevated p-6 sm:p-8 shadow-xl space-y-3">
                <div className="flex flex-wrap items-center gap-3 text-xs">
                  <Link href="/blog" className="inline-flex items-center gap-1 text-ink-muted hover:text-ink">
                    <ArrowLeft size={13} />
                    Blog
                  </Link>
                  <span className="px-2.5 py-0.5 rounded-full bg-brand/10 text-brand-ink font-medium">
                    {post.tag_label || post.category}
                  </span>
                  <span className="inline-flex items-center gap-1 text-ink-muted">
                    <Clock size={12} />
                    {post.reading_minutes} min de leitura
                  </span>
                </div>
                <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-ink leading-tight">
                  {post.title}
                </h1>
                <div className="flex items-center gap-2.5 pt-1 text-xs text-ink-secondary">
                  <img
                    src={post.author_avatar || DR_LI_AUTHOR.avatar}
                    alt={post.author_name || DR_LI_AUTHOR.name}
                    className="w-7 h-7 rounded-full object-cover border border-hairline"
                  />
                  <span>
                    Por <strong className="text-ink">{post.author_name || DR_LI_AUTHOR.name}</strong>
                  </span>
                </div>
              </div>
            </div>
          </div>

          <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-10">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
              {/* Coluna principal */}
              <div className="lg:col-span-8 space-y-8">
                <p className="text-base text-ink-secondary leading-relaxed">{post.summary}</p>

                {/* Resumo do Artigo */}
                {post.summary_bullets && post.summary_bullets.length > 0 && (
                  <div className="rounded-xl border border-hairline bg-surface p-5 sm:p-6 space-y-3">
                    <h2 className="text-base font-semibold text-ink">Resumo do Artigo</h2>
                    <ul className="space-y-2 text-xs sm:text-sm text-ink-secondary">
                      {post.summary_bullets.map((b, i) => (
                        <li key={i} className="flex items-start gap-2">
                          <CheckCircle2 size={15} className="text-brand-ink shrink-0 mt-0.5" />
                          <span>{b}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Corpo do artigo com imagens intercaladas */}
                <article className="space-y-3">
                  {renderArticleBody(post.content_md, post.inline_images)}
                </article>

                {/* FAQ do Artigo */}
                {post.faq && post.faq.length > 0 && (
                  <section id="perguntas-frequentes" className="rounded-xl border border-hairline bg-elevated p-6 space-y-4 scroll-mt-24">
                    <h2 className="text-lg font-semibold text-ink">
                      Perguntas frequentes sobre o tema
                    </h2>
                    <div className="space-y-4 divide-y divide-hairline">
                      {post.faq.map((f, i) => (
                        <div key={i} className={i > 0 ? "pt-4 space-y-1.5" : "space-y-1.5"}>
                          <h3 className="text-sm font-semibold text-ink">{f.q}</h3>
                          <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">{f.a}</p>
                        </div>
                      ))}
                    </div>
                  </section>
                )}

                {/* Fontes do Artigo */}
                {post.sources && post.sources.length > 0 && (
                  <section id="fontes-do-artigo" className="rounded-xl border border-hairline bg-surface p-5 space-y-2.5 scroll-mt-24">
                    <h2 className="text-sm font-semibold text-ink">Fontes do Artigo</h2>
                    <ul className="space-y-1.5 text-xs">
                      {post.sources.map((s, i) => (
                        <li key={i}>
                          <a
                            href={s.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-brand-ink hover:underline inline-flex items-center gap-1.5"
                          >
                            <span>{s.label}</span>
                            <ExternalLink size={11} />
                          </a>
                        </li>
                      ))}
                    </ul>
                  </section>
                )}

                {/* Caixa do Autor (Dr. Li) */}
                <section className="rounded-xl border border-hairline bg-elevated p-5 sm:p-6 flex flex-col sm:flex-row items-start gap-4">
                  <img
                    src={post.author_avatar || DR_LI_AUTHOR.avatar}
                    alt={post.author_name || DR_LI_AUTHOR.name}
                    className="w-16 h-16 rounded-full object-cover border border-hairline shrink-0"
                  />
                  <div className="space-y-1">
                    <p className="text-sm font-semibold text-ink">
                      {post.author_name || DR_LI_AUTHOR.name}
                    </p>
                    <p className="text-[11px] font-medium text-brand-ink">
                      {post.author_role || DR_LI_AUTHOR.role}
                    </p>
                    <p className="text-xs text-ink-secondary leading-relaxed pt-1">
                      {DR_LI_AUTHOR.bio}
                    </p>
                  </div>
                </section>

                <ReformaMcpSpotlightBanner variant="blog" />
                <BlogHorizontalBanner />
              </div>

              {/* Coluna lateral direita: Sumário + Relacionados + Banner Vertical */}
              <aside className="lg:col-span-4 space-y-6">
                {headings.length > 0 && (
                  <div className="rounded-xl border border-hairline bg-elevated p-5 space-y-3">
                    <div className="flex items-center gap-2 text-xs font-semibold text-ink">
                      <ListOrdered size={14} className="text-brand-ink" />
                      <span>Sumário</span>
                    </div>
                    <nav className="flex flex-col gap-1.5 text-xs">
                      {headings.map((h) => (
                        <a
                          key={h.id}
                          href={`#${h.id}`}
                          className={`hover:text-brand-ink transition-colors ${
                            h.level === 3 ? "pl-3 text-ink-muted" : "text-ink-secondary font-medium"
                          }`}
                        >
                          {h.text}
                        </a>
                      ))}
                    </nav>
                  </div>
                )}

                <div className="rounded-xl border border-hairline bg-elevated p-5 space-y-3">
                  <p className="text-xs font-semibold text-ink">Conteúdo relacionado</p>
                  <div className="space-y-3">
                    {relatedPosts.map((rel) => (
                      <Link
                        key={rel.slug}
                        href={`/blog/${rel.slug}`}
                        className="block p-3 rounded-lg border border-hairline bg-surface hover:border-brand/40 transition-colors space-y-1"
                      >
                        <p className="text-xs font-semibold text-ink leading-snug">{rel.title}</p>
                        <span className="text-[11px] text-brand-ink inline-flex items-center gap-1">
                          Leia mais <ArrowRight size={11} />
                        </span>
                      </Link>
                    ))}
                  </div>
                </div>

                <BlogVerticalBanner />
              </aside>
            </div>
          </main>
        </>
      )}
    </div>
  );
}
