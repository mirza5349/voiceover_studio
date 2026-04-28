interface WaveformProps {
  peaks: number[];
  progress?: number;
  color?: string;
  inactiveColor?: string;
  height?: number;
  onSeek?: (fraction: number) => void;
  ariaLabel?: string;
}

export default function Waveform({
  peaks,
  progress = 0,
  color = '#a78bfa',
  inactiveColor = 'rgba(167, 139, 250, 0.32)',
  height = 36,
  onSeek,
  ariaLabel = 'Waveform',
}: WaveformProps) {
  const safe = peaks.length > 0 ? peaks : new Array(48).fill(0);
  const barCount = safe.length;
  const barWidth = 2;
  const gap = 2;
  const total = barCount * (barWidth + gap);

  const handleClick = (e: React.MouseEvent<SVGSVGElement>) => {
    if (!onSeek) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    onSeek(Math.max(0, Math.min(1, x / rect.width)));
  };

  return (
    <svg
      role="img"
      aria-label={ariaLabel}
      viewBox={`0 0 ${total} ${height}`}
      preserveAspectRatio="none"
      onClick={handleClick}
      className={onSeek ? 'cursor-pointer w-full h-full' : 'w-full h-full'}
    >
      {safe.map((value, i) => {
        const h = Math.max(2, value * (height - 2));
        const x = i * (barWidth + gap);
        const y = (height - h) / 2;
        const fraction = (i + 0.5) / barCount;
        const fill = fraction <= progress ? color : inactiveColor;
        return (
          <rect
            key={i}
            x={x}
            y={y}
            width={barWidth}
            height={h}
            rx={1}
            fill={fill}
          />
        );
      })}
    </svg>
  );
}
