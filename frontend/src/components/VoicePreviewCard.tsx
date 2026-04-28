import { useEffect, useMemo, useRef, useState } from 'react';
import { ChevronDown, Loader2, Pause, Play, Wand2 } from 'lucide-react';
import { api } from '../api/client';
import { useStudio } from '../store/useStudio';

function avatarFor(label: string): string {
  const first = label?.trim()?.charAt(0)?.toUpperCase();
  return first || 'V';
}

export default function VoicePreviewCard() {
  const voiceId = useStudio((s) => s.voiceId);
  const setVoiceId = useStudio((s) => s.setVoiceId);
  const voices = useStudio((s) => s.voices);
  const isGenerating = useStudio((s) => s.isGenerating);
  const generate = useStudio((s) => s.generate);

  const voice = useMemo(() => voices.find((v) => v.id === voiceId), [voiceId, voices]);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [isPreviewLoading, setPreviewLoading] = useState(false);
  const [isPreviewPlaying, setPreviewPlaying] = useState(false);

  useEffect(() => {
    return () => {
      audioRef.current?.pause();
      audioRef.current = null;
    };
  }, []);

  useEffect(() => {
    audioRef.current?.pause();
    setPreviewPlaying(false);
  }, [voiceId]);

  const playPreview = async () => {
    if (!voice) return;
    if (isPreviewPlaying) {
      audioRef.current?.pause();
      setPreviewPlaying(false);
      return;
    }
    setPreviewLoading(true);
    try {
      const url = api.previewVoiceUrl(voice.id);
      const el = audioRef.current ?? new Audio();
      audioRef.current = el;
      el.src = url;
      el.crossOrigin = 'anonymous';
      el.onended = () => setPreviewPlaying(false);
      el.onpause = () => setPreviewPlaying(false);
      await el.play();
      setPreviewPlaying(true);
    } catch (err) {
      console.error(err);
      useStudio.getState().setError(`Could not play preview: ${(err as Error).message}`);
    } finally {
      setPreviewLoading(false);
    }
  };

  return (
    <div className="card p-4 lg:p-5 flex flex-col gap-4">
      <div className="relative">
        <select
          value={voiceId}
          onChange={(e) => setVoiceId(e.target.value)}
          className="appearance-none w-full rounded-lg border border-border bg-surface/40 px-3 py-2.5 pr-10 text-sm font-bold focus:outline-none focus:border-accent"
          aria-label="Select voice"
        >
          {voices.map((v) => (
            <option key={v.id} value={v.id}>
              {v.label} - {v.languageLabel}
            </option>
          ))}
        </select>
        <ChevronDown
          size={16}
          className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
        />
        {voice && (
          <div className="text-xs text-muted mt-1 px-1">{voice.languageLabel}</div>
        )}
      </div>

      <div className="flex items-center gap-3">
        <div className="grid place-items-center w-12 h-12 rounded-full bg-gradient-to-br from-pink-500 via-violet-500 to-indigo-500 text-white font-extrabold text-lg shadow-glow">
          {avatarFor(voice?.name ?? '')}
        </div>
        <button
          type="button"
          onClick={() => void playPreview()}
          disabled={isPreviewLoading || !voice}
          className="btn-secondary flex-1 px-3 py-2.5 text-sm"
        >
          {isPreviewLoading ? (
            <Loader2 size={15} className="animate-spin" />
          ) : isPreviewPlaying ? (
            <Pause size={15} />
          ) : (
            <Play size={15} />
          )}
          {isPreviewPlaying ? 'Pause Preview' : 'Preview Voice'}
        </button>
      </div>

      <button
        type="button"
        onClick={() => void generate()}
        disabled={isGenerating}
        className="btn-primary px-4 py-3 text-sm"
        aria-label="Generate audio"
      >
        {isGenerating ? (
          <Loader2 size={16} className="animate-spin" />
        ) : (
          <Wand2 size={16} />
        )}
        {isGenerating ? 'Generating...' : 'Generate Audio'}
      </button>
    </div>
  );
}
