import Link from "next/link";

export default function NotFound() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-bg px-6">
      <div className="text-center">
        <h1 className="prose-promptcut text-6xl tracking-tight gradient-text">404</h1>
        <p className="mt-3 text-ink-mute">That project doesn't exist.</p>
        <Link
          href="/editor/new"
          className="mt-8 inline-block rounded-full bg-accent px-5 py-2 text-sm font-medium text-black transition hover:bg-accent-glow"
        >
          Start a new one
        </Link>
      </div>
    </main>
  );
}
