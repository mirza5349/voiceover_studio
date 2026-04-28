import { useEffect, useMemo, useRef } from 'react';
import {
  ListMusic,
  Music2,
  Pause,
  Play,
  SkipBack,
  SkipForward,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { useStudio } from '../store/useStudio';
import { formatDuration } from '../utils/format';

export default function BottomPlayer() {
  const audios = useStudio((s) => s.audios);
  const currentAudioId = useStudio((s) => s.currentAudioId);
  const setCurrentAudio = useStudio((s) => s.setCurrentAudio);
  const player = useStudio((s) => s.player);
  const setPlayer = useStudio((s) => s.setPlayer);

  const current = useMemo(
    () => audios.find((a) => a.id === currentAudioId) ?? null,
    [audios, currentAudioId],
  );

  const audioElRef = useRef<HTMLAudioElement | null>(null);
  const seekingRef = useRef(false);

  // Setup the singleton audio element.
  useEffect(() => {
    const el = new Audio();
    audioElRef.current = el;
    el.preload = 'metadata';
    el.crossOrigin = 'anonymous';

    const onTime = () => {
      if (!seekingRef.current) {
        setPlayer({ currentTime: el.currentTime });
      }
    };
    const onLoaded = () => {
      setPlayer({ duration: isFinite(el.duration) ? el.duration : 0 });
    };
    const onPlay = () => setPlayer({ isPlaying: true });
    const onPause = () => setPlayer({ isPlaying: false });
    const onEnded = () => {
      setPlayer({ isPlaying: false, currentTime: 0 });
      const list = useStudio.getState().audios;
      const id = useStudio.getState().currentAudioId;
      const idx = list.findIndex((x) => x.id === id);
      const next = list[idx + 1];
      if (next) {
        useStudio.getState().setCurrentAudio(next.id);
        useStudio.getState().setPlayer({ isPlaying: true });
      }
    };
    const onError = () => {
      useStudio.getState().setError('Could not play this audio.');
      setPlayer({ isPlaying: false });
    };

    el.addEventListener('timeupdate', onTime);
    el.addEventListener('loadedmetadata', onLoaded);
    el.addEventListener('play', onPlay);
    el.addEventListener('pause', onPause);
    el.addEventListener('ended', onEnded);
    el.addEventListener('error', onError);

    return () => {
      el.removeEventListener('timeupdate', onTime);
      el.removeEventListener('loadedmetadata', onLoaded);
      el.removeEventListener('play', onPlay);
      el.removeEventListener('pause', onPause);
      el.removeEventListener('ended', onEnded);
      el.removeEventListener('error', onError);
      el.pause();
      audioElRef.current = null;
    };
  }, [setPlayer]);

  // Load source whenever the current audio changes.
  useEffect(() => {
    const el = audioElRef.current;
    if (!el) return;
    if (current) {
      if (el.src !== current.audioUrl) {
        el.src = current.audioUrl;
        el.currentTime = 0;
        setPlayer({ currentTime: 0, duration: current.duration });
      }
      if (player.isPlaying) {
        el.play().catch(() => setPlayer({ isPlaying: false }));
      }
    } else {
      el.pause();
      el.removeAttribute('src');
      setPlayer({ currentTime: 0, duration: 0, isPlaying: false });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [current?.id]);

  // Sync play/pause requests.
  useEffect(() => {
    const el = audioElRef.current;
    if (!el || !current) return;
    if (player.isPlaying && el.paused) {
      el.play().catch(() => setPlayer({ isPlaying: false }));
    } else if (!player.isPlaying && !el.paused) {
      el.pause();
    }
  }, [player.isPlaying, current, setPlayer]);

  // Sync volume.
  useEffect(() => {
    const el = audioElRef.current;
    if (el) el.volume = Math.max(0, Math.min(1, player.volume));
  }, [player.volume]);

  const togglePlay = () => {
    if (!current) {
      const first = useStudio.getState().audios[0];
      if (first) setCurrentAudio(first.id);
      setPlayer({ isPlaying: true });
      return;
    }
    setPlayer({ isPlaying: !player.isPlaying });
  };

  const goPrev = () => {
    const list = audios;
    if (list.length === 0) return;
    if (!current) {
      setCurrentAudio(list[list.length - 1].id);
      return;
    }
    const idx = list.findIndex((a) => a.id === current.id);
    const prev = list[Math.max(0, idx - 1)];
    if (prev && prev.id !== current.id) setCurrentAudio(prev.id);
  };

  const goNext = () => {
    const list = audios;
    if (list.length === 0) return;
    if (!current) {
      setCurrentAudio(list[0].id);
      return;
    }
    const idx = list.findIndex((a) => a.id === current.id);
    const next = list[Math.min(list.length - 1, idx + 1)];
    if (next && next.id !== current.id) setCurrentAudio(next.id);
  };

  const onSeek = (val: number) => {
    const el = audioElRef.current;
    if (!el || !current) return;
    seekingRef.current = true;
    el.currentTime = val;
    setPlayer({ currentTime: val });
    requestAnimationFrame(() => {
      seekingRef.current = false;
    });
  };

  const onVolume = (val: number) => setPlayer({ volume: val });

  const isMuted = player.volume === 0;

  return (
    <footer
      className="sticky bottom-0 z-20 border-t border-border bg-surface/95 backdrop-blur"
      role="region"
      aria-label="Audio player"
    >
      <div className="flex items-center gap-4 px-4 lg:px-8 py-3">
        <div className="flex items-center gap-3 min-w-[160px] max-w-[260px]">
          <div className="grid place-items-center w-10 h-10 rounded-xl bg-accent-soft text-accent shrink-0">
            <Music2 size={16} />
          </div>
          <div className="min-w-0">
            <div className="font-bold text-sm truncate">
              {current?.title ?? 'Nothing playing'}
            </div>
            <div className="text-xs text-muted truncate">
              {current?.voiceLabel ?? 'Generate audio to start playing'}
            </div>
          </div>
        </div>

        <div className="hidden md:flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={goPrev}
            disabled={audios.length === 0}
            aria-label="Previous"
            className="grid place-items-center w-9 h-9 rounded-full hover:bg-white/5 text-muted hover:text-white"
          >
            <SkipBack size={16} />
          </button>
          <button
            type="button"
            onClick={togglePlay}
            disabled={audios.length === 0 && !current}
            aria-label={player.isPlaying ? 'Pause' : 'Play'}
            className="grid place-items-center w-11 h-11 rounded-full bg-gradient-to-br from-indigo-500 to-violet-500 text-white shadow-glow"
          >
            {player.isPlaying ? <Pause size={18} /> : <Play size={18} />}
          </button>
          <button
            type="button"
            onClick={goNext}
            disabled={audios.length === 0}
            aria-label="Next"
            className="grid place-items-center w-9 h-9 rounded-full hover:bg-white/5 text-muted hover:text-white"
          >
            <SkipForward size={16} />
          </button>
        </div>

        <div className="flex items-center gap-3 flex-1 min-w-0">
          <span className="text-xs text-muted tabular-nums">
            {formatDuration(player.currentTime)}
          </span>
          <input
            type="range"
            min={0}
            max={Math.max(0.01, player.duration || current?.duration || 0)}
            step={0.1}
            value={Math.min(player.currentTime, player.duration || current?.duration || 0)}
            onChange={(e) => onSeek(Number(e.target.value))}
            disabled={!current}
            className="flex-1"
            aria-label="Seek"
          />
          <span className="text-xs text-muted tabular-nums">
            {formatDuration(player.duration || current?.duration || 0)}
          </span>
        </div>

        <div className="hidden md:flex items-center gap-2 w-36 shrink-0">
          <button
            type="button"
            onClick={() => onVolume(isMuted ? 1 : 0)}
            aria-label={isMuted ? 'Unmute' : 'Mute'}
            className="text-muted hover:text-white"
          >
            {isMuted ? <VolumeX size={16} /> : <Volume2 size={16} />}
          </button>
          <input
            type="range"
            min={0}
            max={1}
            step={0.01}
            value={player.volume}
            onChange={(e) => onVolume(Number(e.target.value))}
            aria-label="Volume"
            className="flex-1"
          />
        </div>

        <button
          type="button"
          aria-label="Open playlist"
          title="Audio queue"
          className="hidden md:grid place-items-center w-9 h-9 rounded-full hover:bg-white/5 text-muted hover:text-white"
          onClick={() => {
            // Scroll to the generated audios list.
            const el = document.getElementById('generated-audios');
            el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }}
        >
          <ListMusic size={16} />
        </button>
      </div>
    </footer>
  );
}
