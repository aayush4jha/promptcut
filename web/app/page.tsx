import Link from "next/link";
import { ArrowRight, Sparkles, Zap, Play, Palette, Mic, Music } from "lucide-react";

export default function Landing() {
  return (
    <main className="relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 bg-grid [background-size:48px_48px] opacity-30" />
      <div className="pointer-events-none absolute inset-x-0 top-0 h-[600px] bg-radial-fade" />
      <div className="pointer-events-none absolute left-1/2 top-[-180px] h-[400px] w-[700px] -translate-x-1/2 rounded-full bg-accent/20 blur-[120px]" />

      <nav className="relative z-10 mx-auto flex max-w-7xl items-center justify-between px-6 py-6">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-7 w-7 rounded-md bg-gradient-to-br from-accent to-lime" />
          <span className="text-lg font-medium tracking-tight">Promptcut</span>
        </Link>
        <div className="flex items-center gap-6 text-sm text-ink-mute">
          <Link href="#how" className="hover:text-ink">How it works</Link>
          <Link href="#pricing" className="hover:text-ink">Pricing</Link>
          <Link
            href="/editor/new"
            className="rounded-full bg-accent px-4 py-2 font-medium text-black transition hover:bg-accent-glow"
          >
            Open editor
          </Link>
        </div>
      </nav>

      <section className="relative z-10 mx-auto max-w-7xl px-6 pt-24 pb-24 text-center">
        <div className="animate-fade-in-up">
          <div className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-bg-border bg-bg-elev/60 px-3 py-1 text-xs text-ink-mute backdrop-blur">
            <Sparkles className="h-3 w-3 text-accent" />
            Built for D2C performance teams
          </div>
          <h1 className="prose-promptcut mx-auto max-w-4xl text-6xl leading-[1.05] tracking-[-0.03em] md:text-7xl">
            Prompt a brief. <span className="gradient-text-accent">Ship a campaign.</span>
            <br />
            In five days, not two months.
          </h1>
          <p className="mx-auto mt-8 max-w-2xl text-lg leading-relaxed text-ink-mute">
            Promptcut is the AI video editor for ad teams who are done paying agencies ₹20L and
            waiting 8 weeks. Describe the ad. We ship the full campaign — hero, 15 cutdowns, 10
            variants, 5 languages. Ready for Meta.
          </p>
          <div className="mt-10 flex items-center justify-center gap-4">
            <Link
              href="/editor/new"
              className="group inline-flex items-center gap-2 rounded-full bg-accent px-6 py-3 text-base font-medium text-black transition hover:bg-accent-glow"
            >
              Try the editor
              <ArrowRight className="h-4 w-4 transition group-hover:translate-x-1" />
            </Link>
            <Link
              href="#how"
              className="inline-flex items-center gap-2 rounded-full border border-bg-border px-6 py-3 text-base text-ink-mute hover:border-ink-mute hover:text-ink"
            >
              <Play className="h-4 w-4" /> Watch a 90-sec demo
            </Link>
          </div>
          <p className="mt-6 text-xs text-ink-dim">
            No credit card. First campaign free for the first 10 brands.
          </p>
        </div>

        <div className="mt-24 animate-fade-in-up">
          <div className="relative mx-auto max-w-5xl rounded-2xl border border-bg-border bg-bg-elev p-2 shadow-[0_32px_120px_-20px_rgba(255,107,53,0.2)]">
            <div className="rounded-xl bg-bg-sunk p-6">
              <div className="flex items-center gap-2 border-b border-bg-border pb-3 text-xs text-ink-dim">
                <div className="h-2 w-2 rounded-full bg-red-500/80" />
                <div className="h-2 w-2 rounded-full bg-yellow-500/80" />
                <div className="h-2 w-2 rounded-full bg-green-500/80" />
                <span className="ml-3 font-mono">promptcut.ai/editor</span>
              </div>
              <div className="mt-5 grid grid-cols-12 gap-3">
                <div className="col-span-3 space-y-2 rounded-lg bg-bg p-3 text-left">
                  <div className="text-[10px] uppercase tracking-wider text-ink-dim">Assets</div>
                  <div className="h-14 shimmer-bg animate-shimmer rounded" />
                  <div className="h-14 shimmer-bg animate-shimmer rounded" />
                  <div className="h-14 shimmer-bg animate-shimmer rounded" />
                </div>
                <div className="col-span-6 flex flex-col gap-3">
                  <div className="aspect-video rounded-lg bg-gradient-to-br from-accent/30 via-bg-elev to-lime/20 ring-1 ring-bg-border" />
                  <div className="h-20 rounded-lg bg-bg p-3">
                    <div className="flex gap-2">
                      <div className="h-14 w-10 rounded timeline-clip" />
                      <div className="h-14 w-16 rounded timeline-clip active" />
                      <div className="h-14 w-12 rounded timeline-clip" />
                      <div className="h-14 w-20 rounded timeline-clip" />
                      <div className="h-14 w-14 rounded timeline-clip" />
                      <div className="h-14 w-10 rounded timeline-clip" />
                    </div>
                  </div>
                </div>
                <div className="col-span-3 space-y-2 rounded-lg bg-bg p-3 text-left text-xs">
                  <div className="text-[10px] uppercase tracking-wider text-ink-dim">Shots</div>
                  <div className="rounded border border-bg-border p-2 text-ink-mute">
                    <div className="text-[10px] text-accent">00:00 · hook</div>
                    <div className="mt-1">Macro of serum dropper, warm light</div>
                  </div>
                  <div className="rounded border border-lime/40 bg-lime/5 p-2 text-ink">
                    <div className="text-[10px] text-lime">00:03 · product</div>
                    <div className="mt-1">Glass bottle, marble counter</div>
                  </div>
                </div>
              </div>
              <div className="mt-4 flex items-center gap-2 rounded-full border border-bg-border bg-bg px-4 py-3">
                <Sparkles className="h-4 w-4 text-accent" />
                <span className="text-sm text-ink-mute">
                  Make the hook punchier and add Hindi VO...
                </span>
                <div className="ml-auto h-6 w-6 rounded-full bg-accent" />
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="relative z-10 mx-auto max-w-7xl border-t border-bg-border px-6 py-20" id="how">
        <div className="mb-16 text-center">
          <h2 className="prose-promptcut text-4xl tracking-tight md:text-5xl gradient-text">
            The editor that composes with you
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-ink-mute">
            Not another "AI UGC avatar" tool. A real editing surface that reasons about cuts,
            pacing, captions, voice, and music.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <FeatureCard
            icon={<Sparkles className="h-5 w-5" />}
            title="Prompt-driven composition"
            body="Describe the ad. The editor plans shots, pacing, captions, voiceover, and music beats automatically. You iterate with follow-up prompts."
          />
          <FeatureCard
            icon={<Zap className="h-5 w-5" />}
            title="50 variants in parallel"
            body="One brief → 50 ad variants (hook swaps, CTAs, aspect ratios, languages). Native platform crops. Ready for Meta, TikTok, YouTube Shorts."
          />
          <FeatureCard
            icon={<Palette className="h-5 w-5" />}
            title="Brand memory that learns"
            body="Upload a brand book once. Every subsequent campaign uses your colors, fonts, VO voice, and visual style. Campaign #3 ships 2x faster than #1."
          />
          <FeatureCard
            icon={<Mic className="h-5 w-5" />}
            title="Native voice cloning"
            body="Clone your brand voice from a 60-second sample. Multilingual Hindi, Tamil, Telugu, Marathi, Bengali, English — same voice, every language."
          />
          <FeatureCard
            icon={<Music className="h-5 w-5" />}
            title="Music tuned to cuts"
            body="AI-generated commercial-use music matched to your ad's beat structure. No stock-library déjà-vu. Replaceable per variant."
          />
          <FeatureCard
            icon={<Play className="h-5 w-5" />}
            title="Timeline you can actually edit"
            body="When the prompt doesn't nail 2% of the shot, drop into the timeline. Trim, replace, retime. No Premiere, no plugins, no learning curve."
          />
        </div>
      </section>

      <section className="relative z-10 mx-auto max-w-7xl border-t border-bg-border px-6 py-20" id="pricing">
        <div className="mb-14 text-center">
          <h2 className="prose-promptcut text-4xl tracking-tight md:text-5xl gradient-text">
            One flat price. Ten times the output.
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-ink-mute">
            Campaign package pricing. No seats to buy, no credits to count, no surprise bills.
          </p>
        </div>

        <div className="mx-auto grid max-w-5xl grid-cols-1 gap-4 md:grid-cols-3">
          <PriceCard
            name="Pilot"
            price="₹6L"
            tagline="First 10 brands only"
            features={[
              "1 hero + 10 cutdowns + 5 variants",
              "5-day delivery",
              "Named case study",
              "Direct Slack channel",
            ]}
          />
          <PriceCard
            name="Campaign"
            price="₹10L"
            tagline="The standard offer"
            featured
            features={[
              "Hero + 15 cutdowns + 10 variants",
              "5 language localizations",
              "20 static ad units",
              "5-day SLA (or 20% refund)",
              "2 rounds of revisions",
            ]}
          />
          <PriceCard
            name="Retainer"
            price="₹25L/mo"
            tagline="3-month minimum"
            features={[
              "3 campaigns per month",
              "Priority queue",
              "Brand profile continuously tuned",
              "Dedicated project manager",
              "Editor access for your team",
            ]}
          />
        </div>
      </section>

      <section className="relative z-10 border-t border-bg-border">
        <div className="mx-auto max-w-4xl px-6 py-24 text-center">
          <h2 className="prose-promptcut text-5xl tracking-tight gradient-text">
            Stop waiting on your agency.
          </h2>
          <p className="mx-auto mt-6 max-w-xl text-ink-mute">
            Open the editor, paste a brief, and see the first cut in under 10 minutes.
          </p>
          <Link
            href="/editor/new"
            className="group mt-10 inline-flex items-center gap-2 rounded-full bg-accent px-7 py-3 text-base font-medium text-black transition hover:bg-accent-glow"
          >
            Open the editor
            <ArrowRight className="h-4 w-4 transition group-hover:translate-x-1" />
          </Link>
        </div>
      </section>

      <footer className="relative z-10 border-t border-bg-border">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-10 text-sm text-ink-dim">
          <div className="flex items-center gap-2">
            <div className="h-5 w-5 rounded bg-gradient-to-br from-accent to-lime" />
            <span>Promptcut © 2026</span>
          </div>
          <div className="flex items-center gap-6">
            <Link href="#" className="hover:text-ink">Privacy</Link>
            <Link href="#" className="hover:text-ink">Terms</Link>
            <Link href="mailto:aayush@promptcut.ai" className="hover:text-ink">Contact</Link>
          </div>
        </div>
      </footer>
    </main>
  );
}

function FeatureCard({
  icon,
  title,
  body,
}: {
  icon: React.ReactNode;
  title: string;
  body: string;
}) {
  return (
    <div className="group relative rounded-xl border border-bg-border bg-bg-elev p-6 transition hover:border-accent/50">
      <div className="mb-4 inline-flex h-9 w-9 items-center justify-center rounded-md bg-accent/10 text-accent">
        {icon}
      </div>
      <h3 className="mb-2 text-lg font-medium">{title}</h3>
      <p className="text-sm leading-relaxed text-ink-mute">{body}</p>
    </div>
  );
}

function PriceCard({
  name,
  price,
  tagline,
  features,
  featured,
}: {
  name: string;
  price: string;
  tagline: string;
  features: string[];
  featured?: boolean;
}) {
  return (
    <div
      className={`relative rounded-xl border p-6 ${
        featured
          ? "border-accent bg-gradient-to-br from-accent/10 via-bg-elev to-bg-elev shadow-[0_0_48px_-12px_rgba(255,107,53,0.4)]"
          : "border-bg-border bg-bg-elev"
      }`}
    >
      {featured && (
        <div className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-accent px-3 py-1 text-xs font-medium text-black">
          Most popular
        </div>
      )}
      <div className="text-sm text-ink-mute">{name}</div>
      <div className="mt-3 text-4xl font-medium tracking-tight">{price}</div>
      <div className="mt-1 text-sm text-ink-dim">{tagline}</div>
      <ul className="mt-6 space-y-2 text-sm text-ink-mute">
        {features.map((f) => (
          <li key={f} className="flex items-start gap-2">
            <span className="mt-1.5 h-1 w-1 rounded-full bg-accent" />
            <span>{f}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
