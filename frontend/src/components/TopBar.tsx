import { Download, Loader2 } from 'lucide-react';
import { useStudio } from '../store/useStudio';

export default function TopBar() {
  const audios = useStudio((s) => s.audios);
  const isExporting = useStudio((s) => s.isExporting);
  const exportAll = useStudio((s) => s.exportAll);
  const disabled = audios.length === 0 || isExporting;

  return (
    <div className="flex items-start justify-between gap-4 px-6 lg:px-8 pt-7">
      <div>
        <h1 className="text-[26px] lg:text-[28px] font-extrabold tracking-tight">
          Text to Speech
        </h1>
        <p className="text-muted mt-1 text-sm">
          Convert your text into natural sounding speech
        </p>
      </div>

      <button
        type="button"
        onClick={() => void exportAll()}
        disabled={disabled}
        className="btn-primary px-4 py-2.5 text-sm"
        aria-label="Export all generated audios"
        title={
          audios.length === 0
            ? 'Generate audio first to enable export'
            : 'Export all generated audios as a zip'
        }
      >
        {isExporting ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
        Export All
      </button>
    </div>
  );
}
