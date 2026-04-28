import { ChevronDown, LayoutGrid, List as ListIcon, Mic } from 'lucide-react';
import { useStudio } from '../store/useStudio';
import AudioRow from './AudioRow';
import type { ListView, SortOption } from '../types';

const SORT_LABELS: Record<SortOption, string> = {
  newest: 'Newest',
  oldest: 'Oldest',
  title: 'Title',
};

export default function GeneratedAudioList() {
  const audios = useStudio((s) => s.audios);
  const selectedIds = useStudio((s) => s.selectedIds);
  const selectAll = useStudio((s) => s.selectAll);
  const sort = useStudio((s) => s.sort);
  const setSort = useStudio((s) => s.setSort);
  const view = useStudio((s) => s.view);
  const setView = useStudio((s) => s.setView);

  const allSelected = audios.length > 0 && selectedIds.size === audios.length;

  return (
    <section className="flex flex-col gap-3" aria-label="Generated audios">
      <div className="flex flex-wrap items-center gap-3 justify-between">
        <h2 className="text-lg font-extrabold">
          Generated Audios{' '}
          <span className="text-accent">({audios.length})</span>
        </h2>

        <div className="flex flex-wrap items-center gap-3">
          <label className="flex items-center gap-2 text-sm text-muted cursor-pointer">
            <input
              type="checkbox"
              checked={allSelected}
              onChange={selectAll}
              disabled={audios.length === 0}
              aria-label="Select all audios"
              className="accent-violet-500"
            />
            Select All
          </label>

          <div className="relative">
            <select
              value={sort}
              onChange={(e) => setSort(e.target.value as SortOption)}
              className="appearance-none pr-8 pl-3 py-1.5 rounded-lg border border-border bg-transparent text-sm font-semibold text-white focus:outline-none focus:border-accent"
              aria-label="Sort audios"
            >
              {(Object.keys(SORT_LABELS) as SortOption[]).map((s) => (
                <option key={s} value={s}>
                  Sort by: {SORT_LABELS[s]}
                </option>
              ))}
            </select>
            <ChevronDown
              size={14}
              className="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-muted"
            />
          </div>

          <div
            className="inline-flex rounded-lg border border-border overflow-hidden"
            role="group"
            aria-label="View mode"
          >
            <button
              type="button"
              onClick={() => setView('list' as ListView)}
              aria-pressed={view === 'list'}
              className={`px-2 py-1.5 ${
                view === 'list' ? 'bg-accent-soft text-white' : 'text-muted hover:text-white'
              }`}
              aria-label="List view"
            >
              <ListIcon size={15} />
            </button>
            <button
              type="button"
              onClick={() => setView('grid' as ListView)}
              aria-pressed={view === 'grid'}
              className={`px-2 py-1.5 ${
                view === 'grid' ? 'bg-accent-soft text-white' : 'text-muted hover:text-white'
              }`}
              aria-label="Grid view"
            >
              <LayoutGrid size={15} />
            </button>
          </div>
        </div>
      </div>

      {audios.length === 0 ? (
        <div className="card p-10 text-center text-muted">
          <div className="grid place-items-center w-12 h-12 mx-auto mb-3 rounded-full bg-accent-soft text-accent">
            <Mic size={20} />
          </div>
          <div className="font-bold text-white mb-1">No audios yet</div>
          <p className="text-sm">
            Enter your text above and hit{' '}
            <span className="font-bold text-white">Generate Audio</span> to create
            your first voiceover.
          </p>
        </div>
      ) : (
        <div
          className={
            view === 'grid'
              ? 'grid grid-cols-1 xl:grid-cols-2 gap-2.5'
              : 'flex flex-col gap-2.5'
          }
        >
          {audios.map((a) => (
            <AudioRow key={a.id} audio={a} />
          ))}
        </div>
      )}
    </section>
  );
}
