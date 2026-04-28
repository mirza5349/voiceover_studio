import { create } from 'zustand';
import { api } from '../api/client';
import type {
  Audio,
  AudioFormat,
  GenerateMode,
  ListView,
  SortOption,
  StorageInfo,
  VoiceOption,
  VoicesResponse,
} from '../types';

interface PlayerState {
  isPlaying: boolean;
  currentTime: number;
  duration: number;
  volume: number;
}

interface StudioState {
  // Settings
  mode: GenerateMode;
  text: string;
  language: string;
  voiceId: string;
  speakingStyle: string;
  speed: number;
  pitch: number;
  volume: number;
  audioFormat: AudioFormat;
  quality: string;
  addPauseBetweenParagraphs: boolean;
  advancedOpen: boolean;

  // Catalog
  voices: VoiceOption[];
  languages: { code: string; label: string }[];
  speakingStyles: string[];

  // Library
  audios: Audio[];
  selectedIds: Set<string>;
  sort: SortOption;
  view: ListView;
  storage: StorageInfo | null;

  // Playback
  currentAudioId: string | null;
  player: PlayerState;

  // Async / errors
  isGenerating: boolean;
  isExporting: boolean;
  errorMessage: string | null;
  successMessage: string | null;

  // Actions
  setMode: (m: GenerateMode) => void;
  setText: (t: string) => void;
  setLanguage: (l: string) => void;
  setVoiceId: (v: string) => void;
  setSpeakingStyle: (s: string) => void;
  setSpeed: (s: number) => void;
  setPitch: (p: number) => void;
  setVolume: (v: number) => void;
  setAudioFormat: (f: AudioFormat) => void;
  setQuality: (q: string) => void;
  setAddPauseBetweenParagraphs: (v: boolean) => void;
  setAdvancedOpen: (v: boolean) => void;

  setSort: (s: SortOption) => void;
  setView: (v: ListView) => void;
  toggleSelected: (id: string) => void;
  selectAll: () => void;
  clearSelected: () => void;

  setCurrentAudio: (id: string | null) => void;
  setPlayer: (patch: Partial<PlayerState>) => void;

  setError: (msg: string | null) => void;
  setSuccess: (msg: string | null) => void;

  loadVoices: () => Promise<void>;
  loadAudios: () => Promise<void>;
  loadStorage: () => Promise<void>;
  generate: () => Promise<void>;
  renameAudio: (id: string, title: string) => Promise<void>;
  deleteAudio: (id: string) => Promise<void>;
  exportAll: () => Promise<void>;
  clearText: () => void;
}

const STORAGE_KEY = 'voiceover-studio-settings';

interface PersistedSettings {
  language: string;
  voiceId: string;
  speakingStyle: string;
  speed: number;
  pitch: number;
  volume: number;
  audioFormat: AudioFormat;
  quality: string;
  addPauseBetweenParagraphs: boolean;
  mode: GenerateMode;
}

function loadPersisted(): Partial<PersistedSettings> {
  if (typeof localStorage === 'undefined') return {};
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    return JSON.parse(raw) as Partial<PersistedSettings>;
  } catch {
    return {};
  }
}

function persist(state: StudioState) {
  if (typeof localStorage === 'undefined') return;
  const payload: PersistedSettings = {
    language: state.language,
    voiceId: state.voiceId,
    speakingStyle: state.speakingStyle,
    speed: state.speed,
    pitch: state.pitch,
    volume: state.volume,
    audioFormat: state.audioFormat,
    quality: state.quality,
    addPauseBetweenParagraphs: state.addPauseBetweenParagraphs,
    mode: state.mode,
  };
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
  } catch {
    /* ignore */
  }
}

const persisted = loadPersisted();

export const useStudio = create<StudioState>((set, get) => ({
  mode: persisted.mode ?? 'multiple',
  text: '',
  language: persisted.language ?? 'en-US',
  voiceId: persisted.voiceId ?? 'en-US-JennyNeural',
  speakingStyle: persisted.speakingStyle ?? 'General',
  speed: persisted.speed ?? 1.0,
  pitch: persisted.pitch ?? 0,
  volume: persisted.volume ?? 1.0,
  audioFormat: persisted.audioFormat ?? 'mp3',
  quality: persisted.quality ?? 'High (320 kbps)',
  addPauseBetweenParagraphs: persisted.addPauseBetweenParagraphs ?? true,
  advancedOpen: true,

  voices: [],
  languages: [],
  speakingStyles: [],

  audios: [],
  selectedIds: new Set<string>(),
  sort: 'newest',
  view: 'list',
  storage: null,

  currentAudioId: null,
  player: { isPlaying: false, currentTime: 0, duration: 0, volume: 1 },

  isGenerating: false,
  isExporting: false,
  errorMessage: null,
  successMessage: null,

  setMode: (m) => {
    set({ mode: m });
    persist(get());
  },
  setText: (t) => set({ text: t.slice(0, 5000) }),
  setLanguage: (l) => {
    set({ language: l });
    persist(get());
  },
  setVoiceId: (v) => {
    const voice = get().voices.find((x) => x.id === v);
    set({
      voiceId: v,
      language: voice?.language ?? get().language,
    });
    persist(get());
  },
  setSpeakingStyle: (s) => {
    set({ speakingStyle: s });
    persist(get());
  },
  setSpeed: (s) => {
    set({ speed: s });
    persist(get());
  },
  setPitch: (p) => {
    set({ pitch: p });
    persist(get());
  },
  setVolume: (v) => {
    set({ volume: v });
    persist(get());
  },
  setAudioFormat: (f) => {
    set({ audioFormat: f });
    persist(get());
  },
  setQuality: (q) => {
    set({ quality: q });
    persist(get());
  },
  setAddPauseBetweenParagraphs: (v) => {
    set({ addPauseBetweenParagraphs: v });
    persist(get());
  },
  setAdvancedOpen: (v) => set({ advancedOpen: v }),

  setSort: (s) => {
    set({ sort: s });
    void get().loadAudios();
  },
  setView: (v) => set({ view: v }),

  toggleSelected: (id) => {
    const s = new Set(get().selectedIds);
    if (s.has(id)) s.delete(id);
    else s.add(id);
    set({ selectedIds: s });
  },
  selectAll: () => {
    const all = get().audios.map((a) => a.id);
    const current = get().selectedIds;
    if (current.size === all.length) {
      set({ selectedIds: new Set() });
    } else {
      set({ selectedIds: new Set(all) });
    }
  },
  clearSelected: () => set({ selectedIds: new Set() }),

  setCurrentAudio: (id) => set({ currentAudioId: id }),
  setPlayer: (patch) => set({ player: { ...get().player, ...patch } }),

  setError: (msg) => set({ errorMessage: msg }),
  setSuccess: (msg) => set({ successMessage: msg }),

  loadVoices: async () => {
    try {
      const data: VoicesResponse = await api.listVoices();
      set({
        voices: data.voices,
        languages: data.languages,
        speakingStyles: data.speakingStyles,
      });
      const valid = data.voices.find((v) => v.id === get().voiceId);
      if (!valid && data.voices.length > 0) {
        set({ voiceId: data.voices[0].id, language: data.voices[0].language });
      }
    } catch (err) {
      set({ errorMessage: `Could not load voices: ${(err as Error).message}` });
    }
  },

  loadAudios: async () => {
    try {
      const audios = await api.listAudios(get().sort);
      set({ audios });
    } catch (err) {
      set({ errorMessage: `Could not load audios: ${(err as Error).message}` });
    }
  },

  loadStorage: async () => {
    try {
      const storage = await api.getStorage();
      set({ storage });
    } catch (err) {
      // non-critical
      console.warn(err);
    }
  },

  generate: async () => {
    const s = get();
    const text = s.text.trim();
    if (!text) {
      set({ errorMessage: 'Please enter some text to generate audio.' });
      return;
    }
    set({ isGenerating: true, errorMessage: null, successMessage: null });
    try {
      const res = await api.generate({
        text,
        mode: s.mode,
        language: s.language,
        voice: s.voiceId,
        speakingStyle: s.speakingStyle,
        speed: s.speed,
        pitch: s.pitch,
        volume: s.volume,
        format: s.audioFormat,
        quality: s.quality,
        addPauseBetweenParagraphs: s.addPauseBetweenParagraphs,
      });
      const made = res.audios.length;
      set({
        successMessage:
          made > 1
            ? `Generated ${made} audios from your text.`
            : 'Audio generated successfully.',
      });
      await get().loadAudios();
      await get().loadStorage();
      const first = res.audios[0];
      if (first) set({ currentAudioId: first.id });
    } catch (err) {
      set({ errorMessage: (err as Error).message });
    } finally {
      set({ isGenerating: false });
    }
  },

  renameAudio: async (id, title) => {
    try {
      await api.patchAudio(id, title);
      await get().loadAudios();
    } catch (err) {
      set({ errorMessage: (err as Error).message });
    }
  },

  deleteAudio: async (id) => {
    try {
      await api.deleteAudio(id);
      const sel = new Set(get().selectedIds);
      sel.delete(id);
      set({
        selectedIds: sel,
        currentAudioId: get().currentAudioId === id ? null : get().currentAudioId,
      });
      await get().loadAudios();
      await get().loadStorage();
    } catch (err) {
      set({ errorMessage: (err as Error).message });
    }
  },

  exportAll: async () => {
    const s = get();
    if (s.audios.length === 0) {
      set({ errorMessage: 'No audios to export yet.' });
      return;
    }
    set({ isExporting: true, errorMessage: null, successMessage: null });
    try {
      const ids = Array.from(s.selectedIds);
      const blob = await api.exportAll(ids);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'voiceover-studio-export.zip';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      set({
        successMessage:
          ids.length > 0
            ? `Exported ${ids.length} selected audio${ids.length === 1 ? '' : 's'}.`
            : `Exported all ${s.audios.length} audios.`,
      });
    } catch (err) {
      set({ errorMessage: (err as Error).message });
    } finally {
      set({ isExporting: false });
    }
  },

  clearText: () => set({ text: '' }),
}));
