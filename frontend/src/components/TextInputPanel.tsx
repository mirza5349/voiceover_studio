import { Eraser, Sparkles } from 'lucide-react';
import { useStudio } from '../store/useStudio';

const MAX = 5000;

export default function TextInputPanel() {
  const text = useStudio((s) => s.text);
  const setText = useStudio((s) => s.setText);
  const clearText = useStudio((s) => s.clearText);

  const handleAIGenerate = () => {
    // TODO: wire to a real AI text generation endpoint when available.
    window.alert(
      'AI Generate is coming soon. For now, paste or type your text into the box below.',
    );
  };

  return (
    <div className="card p-4 lg:p-5 flex flex-col gap-3">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Enter your text here or paste from anywhere..."
        rows={9}
        maxLength={MAX}
        className="w-full resize-none bg-transparent border border-border rounded-xl p-4 text-sm leading-6 text-white placeholder:text-muted/80 focus:outline-none focus:border-accent"
        aria-label="Text to convert to speech"
      />

      <div className="flex items-center justify-between text-xs text-muted">
        <span>
          {text.length.toLocaleString()} / {MAX.toLocaleString()}
        </span>
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          onClick={handleAIGenerate}
          className="btn-secondary px-4 py-2 text-sm"
          title="Generate text using AI (coming soon)"
        >
          <Sparkles size={15} />
          AI Generate
        </button>
        <button
          type="button"
          onClick={clearText}
          className="btn-secondary px-4 py-2 text-sm"
          aria-label="Clear text"
          disabled={!text}
        >
          <Eraser size={15} />
          Clear
        </button>
      </div>
    </div>
  );
}
