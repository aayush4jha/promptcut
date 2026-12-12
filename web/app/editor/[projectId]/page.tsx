import { notFound } from "next/navigation";
import { EditorShell } from "@/components/EditorShell";

async function fetchProject(projectId: string) {
  const base = process.env.API_BASE || "http://localhost:8000";
  try {
    const res = await fetch(`${base}/projects/${projectId}`, { cache: "no-store" });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

export default async function EditorPage({
  params,
}: {
  params: Promise<{ projectId: string }>;
}) {
  const { projectId } = await params;
  const project = await fetchProject(projectId);
  if (!project) notFound();
  return <EditorShell project={project} />;
}
