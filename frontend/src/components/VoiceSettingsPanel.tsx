import { useMemo } from 'react';
import { ChevronDown, ChevronRight, Settings2, Info } from 'lucide-react';
import { useStudio } from '../store/useStudio';
import type { AudioFormat } from '../types';

const QUALITY_BY_FORMAT: Record<AudioFormat, string[]> = {
  mp3: ['Low (96 kbps)', 'Medium (192 kbps)', 'High (320 kbps)'],
  wav: ['Standard (44.1 kHz)', 'High (48 kHz)'],
};

interface FieldProps {
  label: string;
  children: React.ReactNode;
}

function Field({ label, children }: FieldProps) {
  return (
    <label className="flex flex-col gap-1.5 text-sm">
      <span className="text-muted font-semibold">{label}</span>
      {children}
    </label>
  );
}

interface SliderProps {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (n: number) => void;
  display: string;
}

function Slider({ label, value, min, max, step, onChange, display }: SliderProps) {
  return (
    <div className="flex flex-col gap-1.5 text-sm">
      <div className="flex items-center justify-between">
        <span className="text-muted font-semibold">{label}</span>
        <span className="text-white font-bold">{display}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label={label}
      />
    </div>
  );
}

export default function VoiceSettingsPanel() {
  const language = useStudio((s) => s.language);
  const voiceId = useStudio((s) => s.voiceId);
  const speakingStyle = useStudio((s) => s.speakingStyle);
  const speed = useStudio((s) => s.speed);
  const pitch = useStudio((s) => s.pitch);
  const volume = useStudio((s) => s.volume);
  const audioFormat = useStudio((s) => s.audioFormat);
  const quality = useStudio((s) => s.quality);
  const addPause = useStudio((s) => s.addPauseBetweenParagraphs);
  const advancedOpen = useStudio((s) => s.advancedOpen);

  const setLanguage = useStudio((s) => s.setLanguage);
  const setVoiceId = useStudio((s) => s.setVoiceId);
  const setSpeakingStyle = useStudio((s) => s.setSpeakingStyle);
  const setSpeed = useStudio((s) => s.setSpeed);
  const setPitch = useStudio((s) => s.setPitch);
  const setVolume = useStudio((s) => s.setVolume);
  const setAudioFormat = useStudio((s) => s.setAudioFormat);
  const setQuality = useStudio((s) => s.setQuality);
  const setAddPause = useStudio((s) => s.setAddPauseBetweenParagraphs);
  const setAdvancedOpen = useStudio((s) => s.setAdvancedOpen);

  const voices = useStudio((s) => s.voices);
  const languages = useStudio((s) => s.languages);

  const filteredVoices = useMemo(
    () => voices.filter((v) => v.language === language),
    [voices, language],
  );
  const voice = voices.find((v) => v.id === voiceId);
  const styleOptions = voice?.styles ?? ['General'];

  const qualities = QUALITY_BY_FORMAT[audioFormat];

  const onLanguageChange = (lang: string) => {
    setLanguage(lang);
    const next = voices.find((v) => v.language === lang);
    if (next && next.id !== voiceId) setVoiceId(next.id);
  };

  return (
    <aside className="card p-5 flex flex-col gap-5 w-full lg:w-[320px] xl:w-[340px] shrink-0">
      <h2 className="text-lg font-extrabold">Voice Settings</h2>

      <Field label="Language">
        <div className="relative">
          <select
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            className="input appearance-none pr-9 font-semibold"
            aria-label="Language"
          >
            {languages.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>
          <ChevronDown
            size={16}
            className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
          />
        </div>
      </Field>

      <Field label="Voice">
        <div className="flex items-center gap-2">
          <div className="relative flex-1">
            <select
              value={voiceId}
              onChange={(e) => setVoiceId(e.target.value)}
              className="input appearance-none pr-9 font-semibold"
              aria-label="Voice"
            >
              {filteredVoices.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.label}
                </option>
              ))}
            </select>
            <ChevronDown
              size={16}
              className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
            />
          </div>
          {voice && (
            <span className="pill bg-accent-soft text-accent" title={voice.type}>
              {voice.type.includes('Offline') ? 'Offline' : 'Neural'}
            </span>
          )}
        </div>
      </Field>

      <Field label="Speaking Style">
        <div className="relative">
          <select
            value={speakingStyle}
            onChange={(e) => setSpeakingStyle(e.target.value)}
            className="input appearance-none pr-9 font-semibold"
            aria-label="Speaking style"
          >
            {styleOptions.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <ChevronDown
            size={16}
            className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
          />
        </div>
      </Field>

      <Slider
        label="Speed"
        value={speed}
        min={0.5}
        max={2.0}
        step={0.05}
        onChange={setSpeed}
        display={`${speed.toFixed(1)}x`}
      />
      <Slider
        label="Pitch"
        value={pitch}
        min={-12}
        max={12}
        step={1}
        onChange={setPitch}
        display={`${pitch}`}
      />
      <Slider
        label="Volume"
        value={volume}
        min={0}
        max={1.5}
        step={0.05}
        onChange={setVolume}
        display={`${volume.toFixed(1)}`}
      />

      <button
        type="button"
        onClick={() => setAdvancedOpen(!advancedOpen)}
        className="flex items-center justify-between text-sm text-white font-bold pt-1"
        aria-expanded={advancedOpen}
      >
        <span className="flex items-center gap-2">
          <Settings2 size={15} />
          Advanced Settings
        </span>
        {advancedOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
      </button>

      {advancedOpen && (
        <div className="flex flex-col gap-4">
          <Field label="Audio Format">
            <div className="relative">
              <select
                value={audioFormat}
                onChange={(e) => {
                  const next = e.target.value as AudioFormat;
                  setAudioFormat(next);
                  const list = QUALITY_BY_FORMAT[next];
                  if (!list.includes(quality)) setQuality(list[list.length - 1]);
                }}
                className="input appearance-none pr-9 font-semibold uppercase"
                aria-label="Audio format"
              >
                <option value="mp3">MP3</option>
                <option value="wav">WAV</option>
              </select>
              <ChevronDown
                size={16}
                className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
              />
            </div>
          </Field>

          <Field label="Quality">
            <div className="relative">
              <select
                value={quality}
                onChange={(e) => setQuality(e.target.value)}
                className="input appearance-none pr-9 font-semibold"
                aria-label="Audio quality"
              >
                {qualities.map((q) => (
                  <option key={q} value={q}>
                    {q}
                  </option>
                ))}
              </select>
              <ChevronDown
                size={16}
                className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted"
              />
            </div>
          </Field>

          <label className="flex items-center justify-between text-sm">
            <span className="text-muted font-semibold">
              Add PAUSE Between Paragraphs
            </span>
            <button
              type="button"
              role="switch"
              aria-checked={addPause}
              onClick={() => setAddPause(!addPause)}
              className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                addPause ? 'bg-accent' : 'bg-white/15'
              }`}
            >
              <span
                className={`inline-block h-5 w-5 transform rounded-full bg-white transition-transform ${
                  addPause ? 'translate-x-5' : 'translate-x-1'
                }`}
              />
            </button>
          </label>
        </div>
      )}

      <div className="flex items-start gap-2 rounded-xl border border-accent/30 bg-accent/10 px-3 py-3 text-xs text-white/85">
        <Info size={15} className="text-accent shrink-0 mt-0.5" />
        <span>Each audio will be saved separately in your library.</span>
      </div>
    </aside>
  );
}
