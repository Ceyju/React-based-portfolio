import { useEffect, useRef, useState } from 'react';
import { create } from 'asciinema-player';
import 'asciinema-player/dist/bundle/asciinema-player.css';

export default function GitlogueReplay() {
  const container = useRef(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const player = create(`${import.meta.env.BASE_URL}gitlogue.cast`, container.current, {
      cols: 88,
      rows: 30,
      autoPlay: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
      loop: true,
      controls: false,
      fit: 'both',
      theme: 'portfolio',
      poster: 'npt:0:02',
      terminalFontFamily: 'Consolas, "Liberation Mono", monospace',
    });
    player.addEventListener('error', () => setFailed(true));
    return () => player.dispose();
  }, []);

  return (
    <article className="hud-panel gitlogue-panel">
      <span className="panel-label">COMMIT HISTORY</span>
      <div
        className="gitlogue-player captures-arrows"
        ref={container}
        role="region"
        aria-label="Gitlogue replay of portfolio commit history"
        hidden={failed}
        onTouchStart={(event) => event.stopPropagation()}
        onTouchEnd={(event) => event.stopPropagation()}
      />
      {failed && <p className="empty-state" role="status">Commit history is temporarily unavailable.</p>}
      <a className="text-link gitlogue-credit" href="https://github.com/unhappychoice/gitlogue" target="_blank" rel="noreferrer">POWERED BY GITLOGUE ↗</a>
    </article>
  );
}
