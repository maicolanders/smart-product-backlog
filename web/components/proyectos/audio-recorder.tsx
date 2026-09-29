"use client";

import { useEffect, useRef, useState } from "react";
import { Mic, Square, Trash2, Check } from "lucide-react";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

type RecorderState = "idle" | "requesting" | "recording" | "recorded" | "unsupported" | "denied";

function formatDuration(seconds: number) {
  const m = Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0");
  const s = Math.floor(seconds % 60)
    .toString()
    .padStart(2, "0");
  return `${m}:${s}`;
}

function AudioRecorder({ onRecordingReady }: { onRecordingReady: (file: File) => void }) {
  const [state, setState] = useState<RecorderState>("idle");
  const [seconds, setSeconds] = useState(0);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    // Detección de soporte del navegador: no puede resolverse en el
    // servidor (SSR) ni en el render inicial del cliente sin arriesgar un
    // mismatch de hidratación, así que se confirma tras montar.
    if (!("MediaRecorder" in window)) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setState("unsupported");
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      streamRef.current?.getTracks().forEach((track) => track.stop());
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function startRecording() {
    setState("requesting");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      chunksRef.current = [];

      const recorder = new MediaRecorder(stream);
      mediaRecorderRef.current = recorder;

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunksRef.current.push(event.data);
      };
      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
        setPreviewUrl(URL.createObjectURL(blob));
        streamRef.current?.getTracks().forEach((track) => track.stop());
        setState("recorded");
      };

      recorder.start();
      setState("recording");
      setSeconds(0);
      timerRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
    } catch {
      setState("denied");
    }
  }

  function stopRecording() {
    if (timerRef.current) clearInterval(timerRef.current);
    mediaRecorderRef.current?.stop();
  }

  function discard() {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    chunksRef.current = [];
    setSeconds(0);
    setState("idle");
  }

  function keep() {
    const blob = new Blob(chunksRef.current, {
      type: mediaRecorderRef.current?.mimeType || "audio/webm",
    });
    const extension = blob.type.includes("ogg") ? "ogg" : "webm";
    const file = new File([blob], `grabacion-${Date.now()}.${extension}`, { type: blob.type });
    onRecordingReady(file);
    discard();
  }

  if (state === "unsupported") {
    return (
      <p className="text-sm text-muted-foreground">
        Tu navegador no admite grabación de audio. Puedes cargar un archivo de audio en su lugar.
      </p>
    );
  }

  if (state === "denied") {
    return (
      <div className="flex flex-col gap-2">
        <p className="text-sm text-destructive">
          No pudimos acceder al micrófono. Revisa los permisos del navegador para este sitio.
        </p>
        <Button type="button" variant="outline" size="sm" onClick={() => setState("idle")}>
          Reintentar
        </Button>
      </div>
    );
  }

  if (state === "recorded" && previewUrl) {
    return (
      <div className="flex flex-col gap-3 rounded-lg border border-border bg-background/60 p-4">
        <audio src={previewUrl} controls className="h-9 w-full" />
        <div className="flex items-center gap-2">
          <Button type="button" size="sm" onClick={keep}>
            <Check />
            Usar esta grabación
          </Button>
          <Button type="button" size="sm" variant="ghost" onClick={discard}>
            <Trash2 />
            Descartar
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-3">
      <Button
        type="button"
        variant={state === "recording" ? "default" : "outline"}
        size="sm"
        onClick={state === "recording" ? stopRecording : startRecording}
        disabled={state === "requesting"}
        className={cn(state === "recording" && "bg-destructive hover:bg-destructive/90")}
      >
        {state === "recording" ? <Square className="fill-current" /> : <Mic />}
        {state === "recording"
          ? `Detener · ${formatDuration(seconds)}`
          : state === "requesting"
            ? "Solicitando micrófono..."
            : "Grabar audio"}
      </Button>
      {state === "recording" && (
        <span className="flex size-2 animate-pulse rounded-full bg-destructive" aria-hidden="true" />
      )}
    </div>
  );
}

export { AudioRecorder };
