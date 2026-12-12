"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { toast } from "sonner";
import {
  ArrowLeft,
  Download,
  Film,
  Image as ImageIcon,
  Loader2,
  Mic,
  Music,
  Play,
  Pause,
  Plus,
  Send,
  Sparkles,
  Type,
  Upload,
  Zap,
} from "lucide-react";
import { api, cx, type Asset, type EDL, type Job, type Project, type Shot } from "@/lib/api";

const QUICK_REFINES = [
  { label: "Make cuts faster", prompt: "Reduce each shot by 25% and make the hook punchier." },
  { label: "Punchier hook", prompt: "Rewrite the hook to be bolder and under 5 words." },
  { label: "Swap music to cinematic", prompt: "Replace the music with cinematic trailer-style scoring." },
  { label: "Add Hindi VO", prompt: "Add a Hindi voiceover version alongside the English master." },
  { label: "Stronger CTA", prompt: "Make the final CTA more urgent with scarcity language." },
  { label: "Softer color grade", prompt: "Shift the color grade to warmer, softer natural tones." },
];

export function EditorShell({ project }: { project: Project }) {
  const [job, setJob] = useState<Job | null>(null);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [activeShotId, setActiveShotId] = useState<string | null>(null);
  const [refinePrompt, setRefinePrompt] = useState("");
  const [starting, setStarting] = useState(false);

  useEffect(() => {
    api.listAssets(project.id).then(setAssets).catch(() => {});
    api.listJobs(project.id).then((js) => {
      const latest = js.at(0);
      if (latest) setJob(latest);
    });
  }, [project.id]);

  useEffect(() => {
    if (!job || job.status === "done" || job.status === "failed") return;
    const t = setInterval(async () => {
      try {
        const next = await api.getJob(job.id);
        setJob(next);
        if (next.status === "done" || next.status === "failed") clearInterval(t);
      } catch {
        /* ignore poll errors */
      }
    }, 2500);
    return () => clearInterval(t);
  }, [job]);

  const edl = job?.edl ?? null;
  const activeShot = useMemo(
    () => edl?.shots.find((s) => s.shot_id === activeShotId) ?? edl?.shots[0] ?? null,
    [edl, activeShotId]
  );

  async function start() {
    setStarting(true);
    try {
      const j = await api.createJob(project.id, true);
      setJob(j);
      toast.success("Rendering started. First cut in ~3-6 minutes.");
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setStarting(false);
    }
  }

  async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const files = Array.from(e.target.files ?? []);
    for (const f of files) {
      try {
        const a = await api.uploadAsset(project.id, f);
        setAssets((prev) => [a, ...prev]);
        toast.success(`${f.name} uploaded`);
      } catch (err) {
        toast.error(`Upload failed: ${(err as Error).message}`);
      }
    }
  }

  function submitRefine() {
    if (!refinePrompt.trim()) return;
    toast.info("Refinement iteration queued — shipping in v0.2");
    setRefinePrompt("");
  }

  return (
    <div className="flex h-screen flex-col bg-bg">
      <header className="flex items-center justify-between border-b border-bg-border px-5 py-3">
        <div className="flex items-center gap-4">
          <Link
            href="/"
            className="flex items-center gap-2 text-sm text-ink-mute transition hover:text-ink"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Projects</span>
          </Link>
          <div className="h-5 w-px bg-bg-border" />
          <div>
            <div className="text-sm font-medium">{project.name}</div>
            <div className="text-xs text-ink-dim">
              {edl ? `${edl.duration_s}s · ${edl.aspect_ratio} · ${edl.shots.length} shots` : "Draft"}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {job ? <JobStatusPill job={job} /> : null}
          <button
            onClick={start}
            disabled={starting || (job?.status === "running")}
            className="inline-flex items-center gap-2 rounded-md bg-accent px-4 py-2 text-sm font-medium text-black transition hover:bg-accent-glow disabled:opacity-60"
          >
            {starting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" /> Starting…
              </>
            ) : job?.status === "running" ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" /> Rendering
              </>
            ) : job?.status === "done" ? (
              <>
                <Sparkles className="h-4 w-4" /> Regenerate
              </>
            ) : (
              <>
                <Zap className="h-4 w-4" /> Generate first cut
              </>
            )}
          </button>
          {job?.master_url ? (
            <a
              href={api.fileUrl(job.master_url)}
              download
              className="inline-flex items-center gap-2 rounded-md border border-bg-border px-3 py-2 text-sm text-ink-mute transition hover:border-ink-mute hover:text-ink"
            >
              <Download className="h-4 w-4" /> Master
            </a>
          ) : null}
        </div>
      </header>

      <div className="flex min-h-0 flex-1">
        <aside className="flex w-64 shrink-0 flex-col border-r border-bg-border">
          <div className="flex items-center justify-between border-b border-bg-border px-4 py-3">
            <span className="text-xs uppercase tracking-wider text-ink-dim">Assets</span>
            <label className="cursor-pointer rounded-md border border-bg-border px-2 py-1 text-xs text-ink-mute transition hover:border-accent hover:text-ink">
              <Upload className="mr-1 inline h-3 w-3" />
              Upload
              <input type="file" multiple hidden onChange={onUpload} />
            </label>
          </div>
          <div className="flex-1 space-y-2 overflow-y-auto p-3">
            {assets.length === 0 ? (
              <EmptyAssets />
            ) : (
              assets.map((a) => <AssetTile key={a.id} asset={a} />)
            )}
          </div>

          <div className="border-t border-bg-border p-3">
            <div className="mb-2 text-xs uppercase tracking-wider text-ink-dim">Brief</div>
            <p className="line-clamp-6 text-xs leading-relaxed text-ink-mute">
              {project.brief_text}
            </p>
          </div>
        </aside>

        <main className="flex min-w-0 flex-1 flex-col">
          <div className="relative flex min-h-0 flex-1 items-center justify-center bg-bg-sunk p-8">
            <PreviewPlayer job={job} />
          </div>

          <Timeline edl={edl} activeShotId={activeShotId} onPickShot={setActiveShotId} />

          <div className="border-t border-bg-border bg-bg-elev p-3">
            <div className="mb-2 flex flex-wrap gap-2">
              {QUICK_REFINES.map((q) => (
                <button
                  key={q.label}
                  onClick={() => setRefinePrompt(q.prompt)}
                  className="rounded-full border border-bg-border bg-bg px-3 py-1 text-xs text-ink-mute transition hover:border-accent hover:text-ink"
                >
                  {q.label}
                </button>
              ))}
            </div>
            <div className="flex items-center gap-2 rounded-lg border border-bg-border bg-bg px-3 py-2 focus-within:border-accent">
              <Sparkles className="h-4 w-4 shrink-0 text-accent" />
              <input
                value={refinePrompt}
                onChange={(e) => setRefinePrompt(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") submitRefine();
                }}
                placeholder="Refine the edit — e.g. 'faster cuts in the middle section, stronger CTA'"
                className="flex-1 bg-transparent text-sm text-ink outline-none placeholder:text-ink-dim"
              />
              <button
                onClick={submitRefine}
                className="inline-flex h-7 w-7 items-center justify-center rounded-md bg-accent text-black transition hover:bg-accent-glow"
              >
                <Send className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        </main>

        <aside className="flex w-80 shrink-0 flex-col border-l border-bg-border">
          <div className="border-b border-bg-border px-4 py-3">
            <div className="text-xs uppercase tracking-wider text-ink-dim">Shot details</div>
            <div className="mt-1 text-sm font-medium">
              {activeShot ? `${activeShot.shot_id.toUpperCase()}` : "No shot selected"}
            </div>
          </div>
          <div className="flex-1 overflow-y-auto p-4">
            {activeShot ? (
              <ShotInspector shot={activeShot} />
            ) : (
              <p className="text-sm text-ink-dim">
                Generate a first cut, then click any shot on the timeline to edit it.
              </p>
            )}
          </div>
          {job && job.variant_urls.length > 0 ? <VariantsPanel job={job} /> : null}
        </aside>
      </div>
    </div>
  );
}

function JobStatusPill({ job }: { job: Job }) {
  const color = {
    queued: "bg-ink-dim/30 text-ink-mute",
    running: "bg-lime/20 text-lime",
    done: "bg-accent/20 text-accent",
    failed: "bg-red-500/20 text-red-400",
  }[job.status];
  const label = {
    queued: "Queued",
    running: `Rendering… ${Math.floor(job.elapsed_s)}s`,
    done: `Done · ${Math.round(job.elapsed_s)}s`,
    failed: "Failed",
  }[job.status];
  return (
    <span className={cx("rounded-full px-3 py-1 text-xs font-medium", color)}>{label}</span>
  );
}

function AssetTile({ asset }: { asset: Asset }) {
  return (
    <div className="group flex items-center gap-2 rounded-md border border-bg-border bg-bg-elev p-2 transition hover:border-accent/50">
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded bg-bg">
        {asset.kind === "video" ? (
          <Film className="h-4 w-4 text-ink-mute" />
        ) : (
          <ImageIcon className="h-4 w-4 text-ink-mute" />
        )}
      </div>
      <div className="min-w-0">
        <div className="truncate text-xs">{asset.filename}</div>
        <div className="text-[10px] uppercase tracking-wider text-ink-dim">{asset.kind}</div>
      </div>
    </div>
  );
}

function EmptyAssets() {
  return (
    <div className="flex flex-col items-center justify-center py-10 text-center">
      <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-full bg-bg-elev">
        <Plus className="h-5 w-5 text-ink-dim" />
      </div>
      <p className="text-xs text-ink-dim">
        No assets yet. Upload product shots, UGC clips, or brand footage.
      </p>
    </div>
  );
}

function PreviewPlayer({ job }: { job: Job | null }) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);

  const src = api.fileUrl(job?.master_url);
  const isRendering = job?.status === "running" || job?.status === "queued";

  if (!job) {
    return (
      <div className="aspect-[9/16] max-h-full w-auto overflow-hidden rounded-xl border border-bg-border bg-bg-elev">
        <div className="flex h-full w-full flex-col items-center justify-center p-8 text-center">
          <div className="animate-glow mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-accent/10">
            <Zap className="h-10 w-10 text-accent" />
          </div>
          <h3 className="prose-promptcut text-2xl tracking-tight">Ready when you are</h3>
          <p className="mt-2 max-w-xs text-sm text-ink-mute">
            Click <span className="text-accent">Generate first cut</span> up top to compose the
            campaign from your brief.
          </p>
        </div>
      </div>
    );
  }

  if (isRendering) {
    return (
      <div className="aspect-[9/16] max-h-full w-auto overflow-hidden rounded-xl border border-bg-border">
        <div className="flex h-full w-full flex-col items-center justify-center bg-gradient-to-br from-accent/10 via-bg-elev to-lime/10 p-8 text-center">
          <Loader2 className="mb-6 h-10 w-10 animate-spin text-accent" />
          <h3 className="prose-promptcut text-2xl tracking-tight">Composing your ad</h3>
          <p className="mt-2 max-w-xs text-sm text-ink-mute">
            Planning shots, generating footage, synthesizing voiceover, matching music, rendering.
          </p>
          <div className="mt-6 w-full max-w-xs space-y-2 text-left">
            <StepRow label="Parsing brief" done />
            <StepRow label="Planning shots" done />
            <StepRow
              label="Generating video shots"
              active={job.elapsed_s < 60}
              done={job.elapsed_s >= 60}
            />
            <StepRow
              label="Rendering voiceover"
              active={job.elapsed_s >= 60 && job.elapsed_s < 120}
              done={job.elapsed_s >= 120}
            />
            <StepRow
              label="Assembling master"
              active={job.elapsed_s >= 120 && job.elapsed_s < 180}
              done={job.elapsed_s >= 180}
            />
            <StepRow label="Rendering variants" active={job.elapsed_s >= 180} />
          </div>
        </div>
      </div>
    );
  }

  if (job.status === "failed") {
    return (
      <div className="max-w-md rounded-xl border border-red-500/40 bg-red-500/5 p-6 text-center">
        <h3 className="mb-2 text-lg font-medium text-red-400">Render failed</h3>
        <p className="text-sm text-ink-mute">{job.error_message}</p>
      </div>
    );
  }

  return (
    <div className="relative aspect-[9/16] max-h-full w-auto overflow-hidden rounded-xl border border-bg-border bg-black">
      {src ? (
        <video
          ref={videoRef}
          src={src}
          className="h-full w-full object-contain"
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          loop
          playsInline
        />
      ) : null}
      <button
        onClick={() => {
          const v = videoRef.current;
          if (!v) return;
          v.paused ? v.play() : v.pause();
        }}
        className="absolute inset-0 flex items-center justify-center bg-black/0 opacity-0 transition hover:bg-black/30 hover:opacity-100"
      >
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-accent/90 text-black shadow-xl">
          {playing ? <Pause className="h-7 w-7" /> : <Play className="h-7 w-7" />}
        </div>
      </button>
    </div>
  );
}

function StepRow({ label, done, active }: { label: string; done?: boolean; active?: boolean }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <span
        className={cx(
          "inline-flex h-2 w-2 shrink-0 rounded-full",
          done ? "bg-accent" : active ? "bg-lime animate-pulse" : "bg-ink-dim/30"
        )}
      />
      <span className={done ? "text-ink" : active ? "text-lime" : "text-ink-dim"}>{label}</span>
    </div>
  );
}

function Timeline({
  edl,
  activeShotId,
  onPickShot,
}: {
  edl: EDL | null;
  activeShotId: string | null;
  onPickShot: (id: string) => void;
}) {
  if (!edl) {
    return (
      <div className="border-t border-bg-border px-5 py-4">
        <div className="flex h-16 items-center justify-center rounded-md border border-dashed border-bg-border text-xs text-ink-dim">
          Timeline appears here after the first cut renders.
        </div>
      </div>
    );
  }
  return (
    <div className="border-t border-bg-border bg-bg-elev px-5 py-3">
      <div className="mb-2 flex items-center justify-between text-[10px] uppercase tracking-wider text-ink-dim">
        <span>Timeline · {edl.duration_s}s</span>
        <span className="font-mono">{edl.aspect_ratio}</span>
      </div>
      <div className="flex gap-1">
        {edl.shots.map((shot) => {
          const widthPct = ((shot.end_s - shot.start_s) / edl.duration_s) * 100;
          const isActive = (activeShotId ?? edl.shots[0]?.shot_id) === shot.shot_id;
          return (
            <button
              key={shot.shot_id}
              onClick={() => onPickShot(shot.shot_id)}
              style={{ width: `${widthPct}%` }}
              className={cx(
                "timeline-clip relative h-16 rounded px-2 py-1 text-left transition",
                isActive && "active"
              )}
            >
              <div className="text-[10px] text-ink-dim">
                {shot.start_s.toFixed(1)}–{shot.end_s.toFixed(1)}s
              </div>
              <div className="mt-1 line-clamp-2 text-[11px] leading-tight text-ink">
                {shot.caption ?? shot.source_ref.slice(0, 80)}
              </div>
              <div
                className={cx(
                  "absolute bottom-0 left-0 h-0.5",
                  shot.source === "ai_generated" && "bg-accent",
                  shot.source === "user_upload" && "bg-lime",
                  shot.source === "stock" && "bg-ink-mute",
                  shot.source === "text_only" && "bg-white"
                )}
                style={{ width: "100%" }}
              />
            </button>
          );
        })}
      </div>
    </div>
  );
}

function ShotInspector({ shot }: { shot: Shot }) {
  return (
    <div className="space-y-4">
      <div>
        <div className="mb-1 text-[10px] uppercase tracking-wider text-ink-dim">Timing</div>
        <div className="font-mono text-sm">
          {shot.start_s.toFixed(1)}s → {shot.end_s.toFixed(1)}s ·{" "}
          <span className="text-ink-mute">{(shot.end_s - shot.start_s).toFixed(1)}s</span>
        </div>
      </div>
      <div>
        <div className="mb-1 text-[10px] uppercase tracking-wider text-ink-dim">Source</div>
        <div className="flex items-center gap-2 text-sm">
          <SourceBadge source={shot.source} />
        </div>
      </div>
      <div>
        <div className="mb-1 text-[10px] uppercase tracking-wider text-ink-dim">Prompt</div>
        <div className="rounded-md border border-bg-border bg-bg p-3 font-mono text-xs leading-relaxed text-ink-mute">
          {shot.source_ref}
        </div>
      </div>
      {shot.caption ? (
        <div>
          <div className="mb-1 text-[10px] uppercase tracking-wider text-ink-dim">Caption</div>
          <div className="flex items-center gap-2 rounded-md border border-bg-border bg-bg p-2 text-sm">
            <Type className="h-3.5 w-3.5 text-ink-dim" />
            {shot.caption}
          </div>
        </div>
      ) : null}
      {shot.voiceover ? (
        <div>
          <div className="mb-1 text-[10px] uppercase tracking-wider text-ink-dim">Voiceover</div>
          <div className="flex items-start gap-2 rounded-md border border-bg-border bg-bg p-2 text-sm">
            <Mic className="mt-0.5 h-3.5 w-3.5 text-ink-dim" />
            <span>{shot.voiceover}</span>
          </div>
        </div>
      ) : null}
      <div className="grid grid-cols-2 gap-2">
        <button className="rounded-md border border-bg-border bg-bg py-2 text-xs text-ink-mute transition hover:border-accent hover:text-ink">
          Regenerate shot
        </button>
        <button className="rounded-md border border-bg-border bg-bg py-2 text-xs text-ink-mute transition hover:border-accent hover:text-ink">
          Replace with upload
        </button>
      </div>
    </div>
  );
}

function SourceBadge({ source }: { source: Shot["source"] }) {
  const map = {
    ai_generated: { label: "AI generated", icon: Sparkles, color: "text-accent" },
    user_upload: { label: "Your upload", icon: Upload, color: "text-lime" },
    stock: { label: "Stock b-roll", icon: Film, color: "text-ink-mute" },
    text_only: { label: "Text card", icon: Type, color: "text-ink" },
  }[source];
  const Icon = map.icon;
  return (
    <span className={cx("inline-flex items-center gap-1.5", map.color)}>
      <Icon className="h-3.5 w-3.5" />
      {map.label}
    </span>
  );
}

function VariantsPanel({ job }: { job: Job }) {
  return (
    <div className="border-t border-bg-border p-4">
      <div className="mb-3 flex items-center justify-between">
        <div className="text-xs uppercase tracking-wider text-ink-dim">
          Variants · {job.variant_urls.length}
        </div>
        <a
          href={api.fileUrl(job.variant_urls[0])}
          download
          className="text-xs text-accent hover:text-accent-glow"
        >
          Download all
        </a>
      </div>
      <div className="grid grid-cols-3 gap-2">
        {job.variant_urls.slice(0, 9).map((url) => (
          <a
            key={url}
            href={api.fileUrl(url)}
            target="_blank"
            className="aspect-[9/16] rounded border border-bg-border bg-gradient-to-br from-accent/20 via-bg-elev to-lime/10 transition hover:border-accent"
          />
        ))}
      </div>
    </div>
  );
}
