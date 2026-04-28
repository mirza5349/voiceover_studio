import { useEffect, useRef, useState } from 'react';
import {
  Check,
  Copy,
  Download,
  MoreHorizontal,
  Music2,
  Pause,
  Pencil,
  Play,
  Trash2,
  X,
} from 'lucide-react';
import { useStudio } from '../store/useStudio';
import { api } from '../api/client';
import { formatDuration } from '../utils/format';
import Waveform from './Waveform';
import type { Audio } from '../types';

const TILE_GRADIENTS = [
  'from-violet-500 to-fuchsia-500',
  'from-emerald-400 to-teal-500',
  'from-amber-400 to-orange-500',
  'from-sky-400 to-indigo-500',
  'from-pink-500 to-rose-500',
  'from-lime-400 to-green-500',
];

function tileForId(id: string): string {
  let hash = 0;
  for (let i = 0; i < id.length; i += 1) hash = (hash * 31 + id.charCodeAt(i)) >>> 0;
  return TILE_GRADIENTS[hash % TILE_GRADIENTS.length];
}

interface AudioRowProps {
  audio: Audio;
}

export default function AudioRow({ audio }: AudioRowProps) {
  const selectedIds = useStudio((s) => s.selectedIds);
  const toggleSelected = useStudio((s) => s.toggleSelected);
  const currentAudioId = useStudio((s) => s.currentAudioId);
  const setCurrentAudio = useStudio((s) => s.setCurrentAudio);
  const player = useStudio((s) => s.player);
  const setPlayer = useStudio((s) => s.setPlayer);
  const renameAudio = useStudio((s) => s.renameAudio);
  const deleteAudio = useStudio((s) => s.deleteAudio);

  const isPlaying = currentAudioId === audio.id && player.isPlaying;
  const isCurrent = currentAudioId === audio.id;
  const progress = isCurrent && player.duration > 0 ? player.currentTime / player.duration : 0;

  const [renaming, setRenaming] = useState(false);
  const [titleDraft, setTitleDraft] = useState(audio.title);
  const [menuOpen, setMenuOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const menuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (renaming) inputRef.current?.focus();
  }, [renaming]);

  useEffect(() => {
    if (!menuOpen) return;
    const onClick = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', onClick);
    return () => document.removeEventListener('mousedown', onClick);
  }, [menuOpen]);

  const handlePlay = () => {
    if (isCurrent) {
      setPlayer({ isPlaying: !isPlaying });
    } else {
      setCurrentAudio(audio.id);
      setPlayer({ isPlaying: true });
    }
  };

  const submitRename = async () => {
    const trimmed = titleDraft.trim();
    if (!trimmed || trimmed === audio.title) {
      setRenaming(false);
      setTitleDraft(audio.title);
      return;
    }
    await renameAudio(audio.id, trimmed);
    setRenaming(false);
  };

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(window.location.origin + audio.audioUrl);
      useStudio.getState().setSuccess('Audio link copied to clipboard.');
    } catch {
      useStudio.getState().setError('Could not copy link.');
    } finally {
      setMenuOpen(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm(`Delete "${audio.title}"? This cannot be undone.`)) return;
    setMenuOpen(false);
    await deleteAudio(audio.id);
  };

  const checked = selectedIds.has(audio.id);
  const tile = tileForId(audio.id);

  return (
    <div
      className={`flex items-center gap-4 rounded-2xl border border-border px-3 py-2.5 transition-colors ${
        isCurrent ? 'bg-accent-soft/60' : 'bg-surface/60 hover:bg-surface-2/60'
      }`}
    >
      <button
        type="button"
        onClick={() => toggleSelected(audio.id)}
        aria-label={checked ? 'Deselect audio' : 'Select audio'}
        className={`grid place-items-center w-5 h-5 rounded border ${
          checked
            ? 'bg-accent border-accent text-white'
            : 'bg-transparent border-white/20 hover:border-white/40'
        }`}
      >
        {checked && <Check size={12} />}
      </button>

      <div
        className={`grid place-items-center w-10 h-10 rounded-xl bg-gradient-to-br ${tile} text-white shrink-0`}
      >
        <Music2 size={16} />
      </div>

      <div className="flex flex-col min-w-[160px] max-w-[220px] flex-1 lg:flex-none">
        <div className="flex items-center gap-1.5">
          {renaming ? (
            <input
              ref={inputRef}
              value={titleDraft}
              onChange={(e) => setTitleDraft(e.target.value)}
              onBlur={submitRename}
              onKeyDown={(e) => {
                if (e.key === 'Enter') void submitRename();
                if (e.key === 'Escape') {
                  setRenaming(false);
                  setTitleDraft(audio.title);
                }
              }}
              className="bg-transparent border border-border rounded-md px-2 py-0.5 text-sm font-bold text-white"
            />
          ) : (
            <>
              <div className="font-bold text-sm truncate" title={audio.title}>
                {audio.title}
              </div>
              <button
                type="button"
                onClick={() => {
                  setTitleDraft(audio.title);
                  setRenaming(true);
                }}
                aria-label="Rename audio"
                className="text-muted hover:text-white"
              >
                <Pencil size={13} />
              </button>
            </>
          )}
        </div>
        <div className="text-xs text-muted truncate">
          {audio.voiceLabel} <span className="px-1.5 opacity-60">•</span>
          {formatDuration(audio.duration)} <span className="px-1.5 opacity-60">•</span>
          <span className="uppercase">{audio.format}</span>
        </div>
      </div>

      <div className="flex-1 min-w-[120px] h-9">
        <Waveform peaks={audio.waveform} progress={progress} />
      </div>

      <button
        type="button"
        onClick={handlePlay}
        aria-label={isPlaying ? 'Pause audio' : 'Play audio'}
        className="grid place-items-center w-9 h-9 rounded-full bg-accent-soft hover:bg-accent/30 text-white"
      >
        {isPlaying ? <Pause size={15} /> : <Play size={15} />}
      </button>

      <a
        href={api.downloadAudioUrl(audio.id)}
        download
        aria-label="Download audio"
        className="grid place-items-center w-9 h-9 rounded-full hover:bg-white/5 text-muted hover:text-white"
      >
        <Download size={16} />
      </a>

      <div className="relative" ref={menuRef}>
        <button
          type="button"
          onClick={() => setMenuOpen((v) => !v)}
          aria-label="More actions"
          aria-haspopup="menu"
          aria-expanded={menuOpen}
          className="grid place-items-center w-9 h-9 rounded-full hover:bg-white/5 text-muted hover:text-white"
        >
          <MoreHorizontal size={16} />
        </button>
        {menuOpen && (
          <div
            role="menu"
            className="absolute right-0 top-full mt-1 w-44 rounded-xl border border-border bg-surface-2 shadow-card overflow-hidden z-30"
          >
            <button
              role="menuitem"
              type="button"
              onClick={() => {
                setMenuOpen(false);
                setTitleDraft(audio.title);
                setRenaming(true);
              }}
              className="flex items-center gap-2 w-full px-3 py-2 text-sm hover:bg-white/5"
            >
              <Pencil size={14} /> Rename
            </button>
            <button
              role="menuitem"
              type="button"
              onClick={handleCopyLink}
              className="flex items-center gap-2 w-full px-3 py-2 text-sm hover:bg-white/5"
            >
              <Copy size={14} /> Copy link
            </button>
            <a
              role="menuitem"
              href={api.downloadAudioUrl(audio.id)}
              download
              className="flex items-center gap-2 w-full px-3 py-2 text-sm hover:bg-white/5"
              onClick={() => setMenuOpen(false)}
            >
              <Download size={14} /> Download
            </a>
            <button
              role="menuitem"
              type="button"
              onClick={handleDelete}
              className="flex items-center gap-2 w-full px-3 py-2 text-sm text-rose-400 hover:bg-rose-500/10"
            >
              <Trash2 size={14} /> Delete
            </button>
            <button
              role="menuitem"
              type="button"
              onClick={() => setMenuOpen(false)}
              className="hidden"
            >
              <X size={14} /> Close
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
