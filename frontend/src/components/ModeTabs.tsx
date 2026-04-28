import { AudioLines, Music4 } from 'lucide-react';
import { useStudio } from '../store/useStudio';
import type { GenerateMode } from '../types';

const TABS: { id: GenerateMode; label: string; Icon: any }[] = [
  { id: 'single', label: 'Single Audio', Icon: AudioLines },
  { id: 'multiple', label: 'Multiple Audio', Icon: Music4 },
];

export default function ModeTabs() {
  const mode = useStudio((s) => s.mode);
  const setMode = useStudio((s) => s.setMode);

  return (
    <div className="flex gap-6 border-b border-border" role="tablist">
      {TABS.map(({ id, label, Icon }) => {
        const active = mode === id;
        return (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => setMode(id)}
            className={`flex items-center gap-2 pb-3 -mb-px text-sm font-bold transition-colors ${
              active
                ? 'text-white border-b-[3px] border-accent'
                : 'text-muted hover:text-white/80'
            }`}
          >
            <Icon size={15} />
            {label}
          </button>
        );
      })}
    </div>
  );
}
