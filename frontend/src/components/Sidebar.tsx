import {
  ChevronUp,
  HelpCircle,
  LayoutDashboard,
  LibraryBig,
  Mic2,
  Plus,
  Settings as SettingsIcon,
  LayoutTemplate,
  AudioWaveform,
  type LucideIcon,
} from 'lucide-react';
import { useStudio } from '../store/useStudio';
import { formatGB } from '../utils/format';

interface NavItem {
  id: string;
  label: string;
  icon: LucideIcon;
  active?: boolean;
}

const NAV: NavItem[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, active: true },
  { id: 'audio-library', label: 'Audio Library', icon: LibraryBig },
  { id: 'templates', label: 'Templates', icon: LayoutTemplate },
  { id: 'voice-library', label: 'Voice Library', icon: Mic2 },
  { id: 'settings', label: 'Settings', icon: SettingsIcon },
  { id: 'help', label: 'Help & Support', icon: HelpCircle },
];

export default function Sidebar() {
  const storage = useStudio((s) => s.storage);
  const used = storage?.usedBytes ?? 0;
  const quota = storage?.quotaBytes ?? 10 * 1024 ** 3;
  const pct = quota > 0 ? Math.min(100, (used / quota) * 100) : 0;

  const handleNav = (id: string) => {
    // TODO: wire real routes when navigation pages are added.
    if (id !== 'dashboard') {
      window.alert(`The "${id.replace('-', ' ')}" page is coming soon.`);
    }
  };

  const handleNewProject = () => {
    useStudio.getState().clearText();
    useStudio.getState().clearSelected();
  };

  return (
    <aside className="hidden lg:flex flex-col gap-3 w-[244px] h-full bg-surface/90 border-r border-border px-4 py-5">
      <div className="flex items-center gap-3 px-2">
        <div className="grid place-items-center w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-500 shadow-glow">
          <AudioWaveform size={20} className="text-white" />
        </div>
        <div className="font-extrabold text-[15px] tracking-tight">Voiceover Studio</div>
      </div>

      <button
        type="button"
        onClick={handleNewProject}
        className="btn-primary mt-2 w-full px-3 py-2.5 text-sm"
      >
        <Plus size={16} />
        New Project
      </button>

      <nav className="flex flex-col gap-1 mt-2" aria-label="Main">
        {NAV.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => handleNav(item.id)}
              className={`nav-item ${item.active ? 'nav-item-active' : ''}`}
              aria-current={item.active ? 'page' : undefined}
            >
              <Icon size={16} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="mt-auto" />

      <div className="px-2">
        <div className="text-xs text-muted">Storage Used</div>
        <div className="text-sm font-semibold mt-0.5">
          {formatGB(used)} / {formatGB(quota)}
        </div>
        <div className="mt-2 h-1.5 rounded-full bg-white/10 overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-violet-500 to-fuchsia-400"
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      <button
        type="button"
        className="mt-3 flex items-center gap-3 px-2 py-2 rounded-lg hover:bg-white/5"
      >
        <div className="grid place-items-center w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-violet-500 text-white text-sm font-bold">
          M
        </div>
        <div className="flex-1 text-left">
          <div className="text-sm font-bold">Mirza</div>
          <div className="text-xs text-muted">Free Plan</div>
        </div>
        <ChevronUp size={16} className="text-muted" />
      </button>
    </aside>
  );
}
