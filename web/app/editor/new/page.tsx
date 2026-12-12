"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { toast } from "sonner";
import { ArrowRight, Sparkles, Loader2 } from "lucide-react";
import { api } from "@/lib/api";

const EXAMPLE_BRIEFS = [
  {
    label: "Vitamin C serum launch",
    text: "Launch campaign for our new vitamin C brightening serum. Target urban women 22-35. Hero video 15 seconds for Instagram Reels and Shorts. Hook on dullness pain point, benefits: brightens skin, fades dark spots, lightweight. CTA to shop on mamaearth.in. Energetic upbeat music, warm aesthetic. Want Hindi and English versions.",
  },
  {
    label: "Mineral sunscreen — educational",
    text: "Educational Reels + Meta feed campaign for our new SPF 50 mineral sunscreen. Audience is skincare-savvy women 25-40 who research ingredients. Benefits: non-comedogenic, no white cast, water resistant 80 min. CTA: shop at derma.co. Tone like a dermatologist explaining, not salesy. Soft natural lighting. English. 20 variants for A/B testing.",
  },
  {
    label: "Beard growth kit — bold",
    text: "Bold confident YouTube pre-roll and Shorts for our men's beard growth kit. 30-second hero. Hook: stop wishing for a better beard. Three benefits: faster growth, thicker fill, no patchy spots. Strong CTA to try risk-free. Audience: men 20-32. Dark cinematic look. Cinematic trailer music. Hindi primary, English secondary.",
  },
];

export default function NewProjectPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [brief, setBrief] = useState("");
  const [loading, setLoading] = useState(false);

  async function create() {
    if (!name.trim()) return toast.error("Give your campaign a name first");
    if (brief.trim().length < 20) return toast.error("Brief needs to be at least 20 characters");

    setLoading(true);
    try {
      const project = await api.createProject({ name: name.trim(), brief_text: brief.trim() });
      toast.success("Project created. Opening editor.");
      router.push(`/editor/${project.id}`);
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-bg">
      <nav className="mx-auto flex max-w-5xl items-center justify-between px-6 py-5">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-6 w-6 rounded bg-gradient-to-br from-accent to-lime" />
          <span className="font-medium tracking-tight">Promptcut</span>
        </Link>
      </nav>

      <div className="mx-auto max-w-3xl px-6 pt-14 pb-24">
        <h1 className="prose-promptcut text-5xl tracking-tight gradient-text">
          Start a new campaign
        </h1>
        <p className="mt-3 text-ink-mute">
          Name it, drop a brief, and we'll open the editor with a first cut ready to iterate.
        </p>

        <div className="mt-10 space-y-6">
          <div>
            <label className="mb-2 block text-xs uppercase tracking-wider text-ink-dim">
              Campaign name
            </label>
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Vitamin C Serum Launch — Jan 27"
              className="w-full rounded-lg border border-bg-border bg-bg-elev px-4 py-3 text-ink outline-none transition focus:border-accent"
            />
          </div>

          <div>
            <div className="mb-2 flex items-center justify-between">
              <label className="text-xs uppercase tracking-wider text-ink-dim">Brief</label>
              <div className="flex items-center gap-2 text-xs text-ink-dim">
                <Sparkles className="h-3 w-3 text-accent" />
                Or try an example:
              </div>
            </div>

            <div className="mb-2 flex flex-wrap gap-2">
              {EXAMPLE_BRIEFS.map((ex) => (
                <button
                  key={ex.label}
                  onClick={() => setBrief(ex.text)}
                  className="rounded-full border border-bg-border bg-bg-elev px-3 py-1 text-xs text-ink-mute transition hover:border-accent hover:text-ink"
                >
                  {ex.label}
                </button>
              ))}
            </div>

            <textarea
              value={brief}
              onChange={(e) => setBrief(e.target.value)}
              placeholder="Describe the campaign. Who it's for, hero duration, hook idea, benefits, CTA, tone, platforms, languages. The more specific, the better the first cut."
              rows={10}
              className="w-full resize-none rounded-lg border border-bg-border bg-bg-elev px-4 py-3 font-mono text-sm text-ink outline-none transition focus:border-accent"
            />
            <div className="mt-2 flex items-center justify-between text-xs text-ink-dim">
              <span>{brief.length} / 5000 characters</span>
              <span>Minimum 20</span>
            </div>
          </div>

          <button
            onClick={create}
            disabled={loading}
            className="group inline-flex w-full items-center justify-center gap-2 rounded-lg bg-accent px-6 py-3 font-medium text-black transition hover:bg-accent-glow disabled:opacity-60"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Creating project…
              </>
            ) : (
              <>
                Open the editor
                <ArrowRight className="h-4 w-4 transition group-hover:translate-x-1" />
              </>
            )}
          </button>
        </div>
      </div>
    </main>
  );
}
